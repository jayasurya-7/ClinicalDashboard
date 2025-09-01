import os
import csv
import logging
import subprocess
import pandas as pd
from datetime import datetime

BUCKET_NAME = 'homerclouds'
# BUCKET_NAME = 'homer-data'
# local_base = "/home/ubuntu/CllinicalDash/C:/HOMER-BUCKET-BACKUP"  #  path for downloaded files
local_base = "./META-DATA"  #  path for downlo

PLUTO = ["WFE", "WURD", "FPS", "HOC", "FME1", "FME2"]
MARS = ["SFE", "SABDU", "ELFE"]
DEVICES = ['MARS', 'PLUTO']

output_fields_p = [
    "Date", "HospitalID", "Name", "Status",
    "ConfigWFE", "ConfigWURD", "ConfigFPS", "ConfigHOC", "ConfigFME1", "ConfigFME2",
    "UsedWFE", "UsedWURD", "UsedFPS", "UsedHOC", "UsedFME1", "UsedFME2"
]

output_fields_m = [
    "Date", "HospitalID", "Name", "Status",
    "ConfigSFE", "ConfigSABDU", "ConfigELFE",
    "UsedSFE", "UsedSABDU", "UsedELFE"
]


def run_command(command):
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
    return result.stdout.strip()
def list_login_places():
    command = f"aws s3 ls s3://{BUCKET_NAME}/"
    result = run_command(command)
    return [line.split()[-1].replace("/", "") for line in result.splitlines() if line.strip()]

def list_user_ids(place):
    command = f"aws s3 ls s3://{BUCKET_NAME}/{place}/"
    result = run_command(command)
    return [line.split()[-1].replace("/", "") for line in result.splitlines() if line.strip()]

def download_file(s3_path, local_path):
    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    command = f'aws s3 cp s3://{s3_path} "{local_path}"'
    run_command(command)

def upload_and_remove(local_path, s3_path):
    command = f'aws s3 cp "{local_path}" s3://{s3_path}'
    run_command(command)
    os.remove(local_path)
import boto3

s3 = boto3.client("s3")



def get_user_devices(user_id, place):
    """Return a list of devices (PLUTO/MARS) that exist in user's S3 path"""
    devices_found = []
    device_prefix_map = {
        "PLUTO": f"{place}/{user_id}/Pluto/",
        "MARS": f"{place}/{user_id}/Mars/"
    }

    for device, prefix in device_prefix_map.items():
        try:
            response = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=prefix, MaxKeys=1)
            # print(f"Checking {prefix}: Found =", "Contents" in response)
            if "Contents" in response and response["Contents"]:
                # print("Detected device:", device)
                 devices_found.append(device)
        except Exception as e:
            print(f"Error checking {device} for {user_id}: {e}")

    return devices_found


def process_user(user_id,place,devices):
    output_data = []
   
    for device in devices:

        device_dir = "Pluto" if device == "PLUTO" else "Mars"
        s3_base = f"{BUCKET_NAME}/{place}/{user_id}/{device_dir}"
      

        config_s3 = f"{s3_base}/configdata.csv"
        session_s3 = f"{s3_base}/sessions/sessions.csv"
        
        config_local = f"{local_base}/{place}/{user_id}/{device_dir}/configdata.csv"
        session_local = f"{local_base}/{place}/{user_id}/{device_dir}/sessions/sessions.csv"
        extdata_file = f"{local_base}/{place}/{user_id}/{device_dir}/sessions/extdata.csv"
        date_folder = os.path.join(f'{local_base}/{place}/{user_id}/{device_dir}', "Dates")

        try:
            download_file(config_s3, config_local)
            download_file(session_s3, session_local)

            if not os.path.exists(config_local) or not os.path.exists(session_local):
                continue
            
            config_df = pd.read_csv(config_local)
            if config_df.empty:
                continue
            last_config_row = config_df.iloc[-1]

            session_df = pd.read_csv(session_local, skiprows=2)
            session_df.columns = session_df.columns.str.strip()

            if "DateTime" not in session_df.columns:
                continue

            session_df["DateTime"] = pd.to_datetime(session_df["DateTime"], errors="coerce")
            session_df = session_df.dropna(subset=["DateTime"])
            session_df["DateTime"] = pd.to_datetime(session_df["DateTime"].dt.strftime("%Y-%m-%d %H:%M:%S"))
            session_df["GameDuration"] = round(session_df["MoveTime"] / 60, 2)
            session_df["Date"] = session_df["DateTime"].dt.strftime("%d-%m-%Y")

            # SessionDuration per session
            session_duration_df = session_df.groupby(["Date", "SessionNumber"])["GameDuration"].sum().reset_index()
            session_duration_df.rename(columns={"GameDuration": "SessionDuration"}, inplace=True)
            session_df = pd.merge(session_df, session_duration_df, on=["Date", "SessionNumber"], how="left")

            # Save extended data
            mechanism_key = "Mechanism" if device == "PLUTO" else "Movement"
            extdata_df = session_df[["DateTime", "SessionNumber", "SessionDuration", "GameName", "GameDuration", mechanism_key, "MoveTime"]].copy()
            os.makedirs(date_folder, exist_ok=True)

            extdata_df["DateTime"] = extdata_df["DateTime"].dt.strftime("%d-%m-%Y %H:%M:%S")
            extdata_df.to_csv(extdata_file, index=False)
           
            # Save per-date grouped summaries
            grouped_session_df = session_df.groupby(["Date", "SessionNumber", mechanism_key, "GameName"], as_index=False).agg({
                "GameDuration": "sum"
            })

            for date, date_group in grouped_session_df.groupby("Date"):
                output_date_file_path = os.path.join(date_folder, f"{date}.csv")
                date_group[["SessionNumber", mechanism_key, "GameName", "GameDuration"]].to_csv(output_date_file_path, index=False)
                
            # Filter for today's usage
            current_date = datetime.now().strftime("%Y-%m-%d")
            today_df = session_df[session_df["DateTime"].dt.strftime("%Y-%m-%d") == current_date]
            mechanism_times = today_df.groupby(mechanism_key)["MoveTime"].sum() if not today_df.empty else pd.Series()
            print((mechanism_times / 60).round(2))
            mechanism_times = (mechanism_times / 60).round(2).to_dict()

            user_data = {
                "Date": datetime.now().strftime("%d-%m-%Y"),
                "HospitalID": last_config_row.get("HospitalNumber", ""),
                "Name": last_config_row.get("name", "")
            }

            keys = PLUTO if device == "PLUTO" else MARS
            for key in keys:
                user_data[f"Config{key}"] = float(last_config_row.get(key, 0))
                user_data[f"Used{key}"] = mechanism_times.get(key, 0)

            user_data["Status"] = "Done" if all(user_data[f"Used{key}"] >= user_data[f"Config{key}"] for key in keys) else "InComplete"
         
            output_data.append(user_data)

        except Exception as e:
            logging.error(f"Failed for {user_id} / {device}: {e}")

       

    return output_data


def main():
    
    pluto_all, mars_all,controller_all = [], [],[]
    global s3_base
    places = list_login_places()
    # places = ['Ranipet']
    print(f"Script ran at: {datetime.now()}")
    print(places)
    for place in places:
        
        users = list_user_ids(place)
        print(users)
        for user in users:
            data = []
            devices = get_user_devices(user,place)
            print(devices)
            if devices:
              data = process_user(user,place,devices)
              for row in data:
                    if "ConfigWFE" in row:
                        pluto_all.append(row)
                    else:
                        mars_all.append(row)
            else:
                controller_all.append({
                    "Date": datetime.now().strftime("%d-%m-%Y"),
                    "HospitalID": user,  # fill if available
                    "place":place,
                    "Group": "Controller"
                })
                

            output_dir = os.path.join(local_base, place)
            os.makedirs(output_dir, exist_ok=True)  # Ensure directory exists
            
        
            pd.DataFrame(pluto_all, columns=output_fields_p).to_csv(os.path.join(local_base,place, "plutoUserDetails.csv"), index=False)
            
            pd.DataFrame(mars_all, columns=output_fields_m).to_csv(os.path.join(local_base,place, "marsUserDetails.csv"), index=False)
            if controller_all:
                pd.DataFrame(controller_all, columns=["Date", "HospitalID", "place", "Group"]).to_csv(os.path.join(local_base, place, "controllerUserDetails.csv"), index=False)
        pluto_all.clear()
        mars_all.clear()
        controller_all.clear()

    print("Processing completed.")

if __name__ == "__main__":
    main()
