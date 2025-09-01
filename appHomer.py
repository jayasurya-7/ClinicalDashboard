from flask import Flask, render_template, request, jsonify
import csv
import os
import json
import pandas as pd
from datetime import datetime, timedelta
from werkzeug.security import check_password_hash, generate_password_hash
import pytz
import shutil

import subprocess

bucketName = 'homerclouds'
path_r= "./META-DATA"
pluto_lable = 'Pluto'
mars_lable = 'Mars'
actilife_lable = 'actilife'

admin_login= 'admin'

pluto_mechanism =["WFE", "WURD", "FPS", "HOC", "FME1", "FME2"]
mars_mechanism = ["SFE", "SABDU", "ELFE"]

file_header_startDate = "Startdate"
file_header_endDate = "end"
file_header_DateTime ='DateTime'


folder_name_Dates = "Dates"
file_name_configdata = "configdata.csv"
file_name_controlUserDetails = "controllerUserDetails.csv"

pluto_config_data_header = ["Date", "name", "HospitalNumber", "Startdate", "end", "age", "time",*pluto_mechanism, "TrainingSide", "Location","Group"]
mars_config_data_header=["Date", "name", "HospitalNumber", "Startdate", "end", "age", "time",*mars_mechanism,"forearmLength", "upperarmLength", "TrainingSide","Location","Group"]
actilife_config_data_header = ["Date", "name", "HospitalNumber", "Startdate", "end", "age", "Location","Group"]

app = Flask(__name__)

global DEVICE_NAME
DEVICE_NAME = 'Pluto'
LOG_DIR = "user_logs"

if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)
@app.route('/')
def index():
    return render_template('index.html')

login_credentials = {
    "MP-HS-1001": {"place": "Manipal", "password": generate_password_hash("manipal@123")},
    "RP-HS-1002": {"place": "Ranipet", "password": generate_password_hash("ranipet@123")},
    "LK-HS-1003": {"place": "Ludhiana", "password": generate_password_hash("ludhiana@123")},
    "LAB-HS-DATA": {"place": admin_login, "password": generate_password_hash("lab@123")},
    # "MP-HS-2001": {"place": "Manipal", "password": generate_password_hash("manipal@123")},
    # "RP-HS-2002": {"place": "Ranipet", "password": generate_password_hash("ranipet@123")},
    # "LK-HS-2003": {"place": "Ludhiana", "password": generate_password_hash("lucknow@123")},
}

role_experimental = ['MP-HS-1001','RP-HS-1002','LK-HS-1003','LAB-HS-DATA']
role_controller=['MP-HS-2001','RP-HS-2002','LK-HS-2003']
@app.route("/track-activity", methods=["POST"])
def track_activity():
    data = request.get_json()
    user_id = data.get("user_id", "unknown")
    
    if not user_id:
        return jsonify({"error": "Missing user_id"}), 400

    filename = os.path.join(LOG_DIR, f"{user_id}.jsonl")
    
    with open(filename, "a") as f:
        f.write(json.dumps(data) + "\n")
    
    return jsonify({"status": "activity logged"})
@app.route("/validate_login", methods=["POST"])
def validate_login():
    data = request.json
    loginid = data.get("loginid", "").strip()
    password = data.get("password", "").strip()

    if not loginid or not password:
        return jsonify({"status": "error", "message": "Login ID and Password cannot be empty."}), 400

    user = login_credentials.get(loginid)
    if user and check_password_hash(user["password"], password):
       
        return jsonify({
            "status": "success",
            "loginid": loginid,
            "place": user["place"],
           
        }), 200
    else:
        return jsonify({"status": "error", "message": "Invalid Login ID or Password."}), 401
    
@app.route("/register_new_user", methods=['post'])
def registerNewUser():
    ##need to create check for all id do not all to create new user 
    
    try:
        data = request.get_json()
        username = data.get('username')
        hospital_id = data.get('hospitalId')
        start_date = data.get('startDate')
        end_date = data.get('endDate')
        age = data.get('age')
        location = data.get('location')
        training_side = data.get('trainingSide')
        group = data.get('group')
        # device = data.get('device')  # May be None for controller
        prescribed_times_Pluto = data.get('prescribedTimesPluto', [])  # list of dicts
        prescribed_times_Mars = data.get('prescribedTimesMars', [])  # list of dicts
       
        start_date = datetime.strptime(start_date, "%Y-%m-%d").strftime("%d-%m-%Y")
        end_date = datetime.strptime(end_date, "%Y-%m-%d").strftime("%d-%m-%Y")
        # Sum prescribed times
        total_time_pluto = sum(float(p.get('time', 0)) for p in prescribed_times_Pluto)
        total_time_mars = sum(float(p.get('time', 0)) for p in prescribed_times_Mars)
        header = actilife_config_data_header
        local_folder_path = os.path.join(path_r, LOGIN_PLACE,hospital_id)
        if group == "experimental":
                header_pluto = pluto_config_data_header
                mech_values_pluto = [p.get('time', 0) for p in prescribed_times_Pluto]  # Should be 6 values
                rowPluto = [
                    datetime.now().strftime("%d-%m-%Y"),
                    username,
                    hospital_id,
                    start_date,
                    end_date,
                    age,
                    total_time_pluto
                ] + mech_values_pluto + [training_side, location,group]
                header_mars = mars_config_data_header
                mech_values_mars = [p.get('time', 0) for p in prescribed_times_Mars]  # Should be 3 values
                # Add forearmLength, upperarmLength if present
                mech_values_mars += [data.get("forearmLength", "150"), data.get("upperarmLength", "250")]
                rowMars = [
                    datetime.now().strftime("%d-%m-%Y"),
                    username,
                    hospital_id,
                    start_date,
                    end_date,
                    age,
                    total_time_mars
                ] + mech_values_mars + [training_side, location,group]
                
                
                for device in ["Pluto","Mars"]:
                    try:
                        # Try writing and uploading
                        if device == "Pluto":
                            header = header_pluto
                            row = rowPluto
                        else:
                            header = header_mars
                            row = rowMars
                        success =  write_and_upload_config_data(hospital_id, device, row, header)
                        if not success:
                            raise Exception
                    except Exception as upload_err:
                        # If failed, delete local folder
                            
                            Datepath = os.path.join(local_folder_path,hospital_id,folder_name_Dates)
                            if not os.path.isdir(Datepath):
                                 cleanup_user_folder(local_folder_path,device,file_name_configdata)
                            raise upload_err
                    
              
                return jsonify({
                    "status": "success",
                    "message": "User registered and data uploaded."
                   
                }), 200
        else:
            device = actilife_lable
            row = [
                datetime.now().strftime("%d-%m-%Y"),
                username,
                hospital_id,
                start_date,
                end_date,
                age,
                location,
                group
             ]

            if device == actilife_lable:
                try:
                    success = write_and_upload_config_data(hospital_id,device,row,header)
                    data = [ datetime.now().strftime("%d-%m-%Y"),hospital_id,location,group]  
                    
                    if success:
                       write_data_in_controlUserDetails(LOGIN_PLACE,header,data)
                    else:
                        raise Exception("S3 Upload failed")
                    
                except Exception as upload_err:   
         
                    cleanup_user_folder(local_folder_path,device,file_name_configdata)
                    raise upload_err
    
            return jsonify({
                "status": "success",
                "message": "User registered and data uploaded."
              
            }), 200

    except Exception as e:
           Datepath = os.path.join(local_folder_path,hospital_id,folder_name_Dates)
           if not os.path.isdir(Datepath):
                cleanup_user_folder(local_folder_path,device,file_name_configdata)
           print("Error:", e)
           return jsonify({"status": "error", "message": f"Failed: {str(e)}"}), 400

def cleanup_user_folder(base_path, device, config_filename):
    import shutil
    config_file = os.path.join(base_path, device, config_filename)
    if os.path.exists(config_file):
        os.remove(config_file)
    device_path = os.path.join(base_path, device)
    if os.path.isdir(device_path):
        shutil.rmtree(device_path, ignore_errors=True)
    if os.path.isdir(base_path):
        shutil.rmtree(base_path, ignore_errors=True)

def write_data_in_controlUserDetails(login_place,header,data):
    contoluserdetailspath = os.path.join(path_r,login_place,file_name_controlUserDetails)
    if os.path.exists(contoluserdetailspath):
        try:
            file_exists = os.path.isfile(contoluserdetailspath)
            with open(contoluserdetailspath, "a" if file_exists else "w", newline='', encoding='utf-8') as f:
                csvwriter = csv.writer(f)
                if not file_exists:
                    csvwriter.writerow(header)
                csvwriter.writerow(data)
        except Exception as e:
            raise Exception(f"File write error: {str(e)}")

@app.route('/get_userId', methods=['POST'])
def get_hospital_ids():
    hospital_info = []
    device_name = request.form["search_term"]

    global placeinfo, LOGIN_PLACE, DEVICE_NAME
    placeinfo = {}
    LOGIN_PLACE = request.form["LoginId"]
    DEVICE_NAME = device_name

    local_hospital_ids = set()

    def read_csv_file(path, default_status, role_key="role", role_value=None, place=None):
        try:
            with open(path, mode='r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                for row in csv_reader:
                    hospital_id = row.get('HospitalID')
                    status = row.get('Status', default_status)
                    role = row.get('Group') if role_value is None else role_value

                    hospital_info.append({
                        'HospitalID': hospital_id,
                        'Status': status,
                        'role': role
                    })

                    if place:
                        placeinfo[hospital_id] = place
                    local_hospital_ids.add(hospital_id)
        except Exception as e:
            print(f"[ERROR] Failed to read {path}: {e}")

    if LOGIN_PLACE == admin_login:
        folders = [f for f in os.listdir(path_r) if os.path.isdir(os.path.join(path_r, f))]
        s3_user_ids_by_place = list_all_user_ids_from_local(device_name)  

        for place in folders:
            # print(place)
            exp_csv = os.path.join(path_r, place, f"{device_name.lower()}UserDetails.csv")
            ctrl_csv = os.path.join(path_r, place, file_name_controlUserDetails)

            read_csv_file(exp_csv, default_status="", role_value="experimental", place=place)
            read_csv_file(ctrl_csv, default_status="", role_key="Group", role_value=None, place=place)

            # ✅ Add AWS-only users for this place
            aws_ids = s3_user_ids_by_place.get(place, set())
            for user_id in aws_ids:
                if user_id not in local_hospital_ids:
                    hospital_info.append({
                        'HospitalID': user_id,
                        'Status': "not-activated",
                        'role': "not_activated"
                    })

    else:
        exp_csv = os.path.join(path_r, LOGIN_PLACE, f"{device_name.lower()}UserDetails.csv")
        ctrl_csv = os.path.join(path_r, LOGIN_PLACE, file_name_controlUserDetails)

        read_csv_file(exp_csv, default_status="", role_value="experimental")
        read_csv_file(ctrl_csv, default_status="", role_key="Group", role_value=None)

        # Fetch only once for this place
        s3_user_ids_by_place = list_all_user_ids_from_local(device_name)
     
        aws_ids = s3_user_ids_by_place.get(LOGIN_PLACE, set())
   
        for user_id in aws_ids:
            if user_id not in local_hospital_ids:
                hospital_info.append({
                    'HospitalID': user_id,
                    'Status': "not-activated",
                    'role': "not_activated"
                })

    return jsonify({'hospital_info': hospital_info})

def list_all_user_ids_from_local(device_name):
    """Fetch all user IDs by reading local configdata.csv files for the given device."""
    user_ids_by_place = {}

    for place in os.listdir(path_r):
        place_path = os.path.join(path_r, place)
        # print(place_path)
        if not os.path.isdir(place_path):
            continue

        # Look under each user's configdata.csv inside the device folder
        for hospital_id in os.listdir(place_path):
          
            user_path = os.path.join(place_path, hospital_id, device_name)
            config_file = os.path.join(user_path, file_name_configdata)
            if os.path.exists(config_file):
                if place not in user_ids_by_place:
                    user_ids_by_place[place] = set()
                user_ids_by_place[place].add(hospital_id)
        
    return user_ids_by_place

##read form aws
@app.route('/get_user_data', methods=['POST'])
def getUserData():
    user_name = request.form.get('Name')
    device_name = request.form.get('devicename')
    if not user_name or not device_name:
        return jsonify({"status": "error", "message": "Name or device name parameter is missing"}), 400
    if LOGIN_PLACE == admin_login:
      file_path = os.path.join(path_r,placeinfo.get(user_name), user_name, device_name, file_name_configdata)
    else:
        file_path = os.path.join(path_r,LOGIN_PLACE, user_name, device_name, file_name_configdata)
    if not os.path.exists(file_path):
        return jsonify({"status": "error", "message": "CSV file not found"}), 404

    if user_name:
        try:
            header = []
            last_row = []
            with open(file_path, "r") as file:
                csvreader = csv.reader(file)
                header = next(csvreader) 
                for row in csvreader:
                    last_row = row    
            response = {
                "status": "success",
                "message": f"Data received for user {user_name}",
                "data": {
                    "header": header,
                    "last_row": last_row
                }
            }
            return jsonify(response), 200  # Return JSON response with HTTP 200
        except Exception as e:
            print(f"Error processing CSV file: {e}")
            return jsonify({"status": "error", "message": "Failed to process CSV file"}), 500
    else:
        return jsonify({"status": "error", "message": "Name parameter is missing"}), 400

##read form aws
@app.route('/get_last_modified_Actilife',methods = ['POST'])
def get_last_modifed_left_acti():
    user_name = request.form.get('Name')
    useHand = request.form.get('Hand')
    print(user_name,useHand)
    if LOGIN_PLACE == admin_login:
        s3_key_prefix = f"{placeinfo.get(user_name)}/{user_name}/{actilife_lable}/{useHand}"
    else:
        s3_key_prefix = f"{LOGIN_PLACE}/{user_name}/{actilife_lable}/{useHand}"
    
    try:
        command = [
            "aws", "s3api", "list-objects-v2",
            "--bucket", bucketName,
            "--prefix", s3_key_prefix,
            "--query", "sort_by(Contents,&LastModified)[-1].[Key,LastModified]",
            "--output", "json"
        ]
        
        # print("Running command:", " ".join(command))
        result = subprocess.run(command, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise Exception(result.stderr.strip())
        
        output = result.stdout.strip()
        
        # Parse JSON result: [Key, LastModified]
        key_lastmodified = json.loads(output)
        
        if not key_lastmodified or len(key_lastmodified) != 2:
            raise Exception("Unexpected result format from AWS CLI.")
        
        s3_key, last_modified_utc = key_lastmodified
        
        # Convert to datetime
        utc_time = datetime.fromisoformat(last_modified_utc.replace("Z", "+00:00"))
        
        # Convert to IST
        ist_timezone = pytz.timezone("Asia/Kolkata")
        last_modified_ist = utc_time.astimezone(ist_timezone)
        formatted_time = last_modified_ist.strftime("%Y-%m-%d %H:%M:%S")
        # print(formatted_time)
        return jsonify({
            "status": "success",
            "useHand": useHand,
            "key": s3_key,
            "last_modified": formatted_time
        }), 200

    except Exception as e:
        print(f"Error fetching last modified time from S3: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 200


@app.route('/get_last_modified', methods=['POST'])
def get_last_modified():
    user_name = request.form.get('Name')
    device_name = request.form.get('devicename')
    print(user_name,device_name)
    # print("Device name :"+ user_name + device_name )
    if not user_name or not device_name:
        return jsonify({"status": "error", "message": "Name or device name parameter is missing"}), 400

    if LOGIN_PLACE == admin_login:
        s3_key = f"{placeinfo.get(user_name)}/{user_name}/{device_name}/{file_name_configdata}"
    else:
        s3_key = f"{LOGIN_PLACE}/{user_name}/{device_name}/{file_name_configdata}"
    
    try:
        command = [
            "aws", "s3api", "head-object",
            "--bucket", bucketName,
            "--key", s3_key,
            "--query", "LastModified",
            "--output", "text"
        ]
        # print(command)
        result = subprocess.run(command, capture_output=True, text=True)

        if result.returncode != 0:
            raise Exception(result.stderr.strip())

        utc_time_str = result.stdout.strip()

            # Parse ISO 8601 timestamp with timezone offset
        utc_time = datetime.fromisoformat(utc_time_str)

        # Convert to IST
        ist_timezone = pytz.timezone("Asia/Kolkata")
        last_modified_ist = utc_time.astimezone(ist_timezone)
        formatted_time = last_modified_ist.strftime("%Y-%m-%d %H:%M:%S")

        return jsonify({
            "status": "success",
            "last_modified": formatted_time
        }), 200

    except Exception as e:
        print(f"Error fetching last modified time from S3: {e}")
        return jsonify({
            "status": "error",
            "message": "Failed to fetch last modified timestamp"
        }), 500
    

@app.route('/update_data_in_aws', methods=['POST'])
def uploadUpdatedData():
    try:
        # Get form data from AJAX
        data = request.form.getlist('updatedData[]')
        user_name = request.form.get('userName')
        device_name = request.form.get('deviceName')
        data_list = list(data)

        # Decide header based on device
        if device_name == pluto_lable:
            header = pluto_config_data_header
        else:
            header = mars_config_data_header
            
        write_and_upload_config_data(user_name, device_name, data_list, header)

        return jsonify({
            "status": "success",
            "message": "Data written and uploaded successfully to AWS.",
          
        }), 200

    except Exception as e:
        return jsonify({"status": "error", "message": f"Server error: {str(e)}"}), 500
    

def write_and_upload_config_data(user_name, device_name, data_list, header_row):
  
    # Create file path and S3 key
    if LOGIN_PLACE == admin_login:
        s3_key = f"{placeinfo.get(user_name)}/{user_name}/{device_name}/{file_name_configdata}"
        file_path = os.path.join(path_r, placeinfo.get(user_name), user_name, device_name, file_name_configdata)
    else:
        s3_key = f"{LOGIN_PLACE}/{user_name}/{device_name}/{file_name_configdata}"
        file_path = os.path.join(path_r, LOGIN_PLACE, user_name, device_name,file_name_configdata)
    
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    try:
        
        file_exists = os.path.isfile(file_path)
        with open(file_path, "a" if file_exists else "w", newline='', encoding='utf-8') as f:
            csvwriter = csv.writer(f)
            if not file_exists:
                csvwriter.writerow(header_row)
            csvwriter.writerow(data_list)
    except Exception as e:
        raise Exception(f"File write error: {str(e)}")

    try:
        command = [
            "aws", "s3", "cp",
            file_path,
            f"s3://{bucketName}/{s3_key}"
        ]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            # raise Exception(result.stderr.strip())
             return False
            
       
    except Exception as e:
        return False
        # raise Exception(f"S3 upload error: {str(e)}")
    return True
@app.route('/get_hospital_details/<hospital_id>', methods=['GET'])
def get_hospital_details(hospital_id):
    try:
        # print(LOGIN_PLACE)
        if LOGIN_PLACE == admin_login:
            config_file = os.path.join(path_r,placeinfo.get(hospital_id),hospital_id,DEVICE_NAME ,file_name_configdata)
            session_file = os.path.join(path_r,placeinfo.get(hospital_id),hospital_id,DEVICE_NAME, "sessions/sessions.csv")
        else:
            config_file = os.path.join(path_r, LOGIN_PLACE,hospital_id,DEVICE_NAME ,file_name_configdata)
            session_file = os.path.join(path_r, LOGIN_PLACE,hospital_id,DEVICE_NAME, "sessions/sessions.csv")
        # print(config_file, session_file)
        if not os.path.exists(config_file) or not os.path.exists(session_file):
            return jsonify({"error": "Data not found for the given Hospital ID"}), 404

        # Load config data
        config_df = pd.read_csv(config_file)
        if config_df.empty:
            return jsonify({"error": "Config data is empty"}), 404
      
        start_date = pd.to_datetime(config_df.iloc[-1][file_header_startDate], format="%d-%m-%Y")
        end_date = pd.to_datetime(config_df.iloc[-1][file_header_endDate], format="%d-%m-%Y")
        total_days = (end_date - start_date).days + 1

        # Load session data
        session_df = pd.read_csv(session_file,skiprows=2)
        session_df[file_header_DateTime] = pd.to_datetime(session_df[file_header_DateTime], format="%Y-%m-%d %H:%M:%S")
        total_usage_days = session_df[file_header_DateTime].dt.date.nunique()
        session_df = session_df[(session_df[file_header_DateTime].dt.date >= start_date.date()) &
                                    (session_df[file_header_DateTime].dt.date <= end_date.date())]
        # Calculate unique usage days within the range
        usage_days = session_df[file_header_DateTime].dt.date.nunique() 
        return jsonify({
            "start_date": start_date.strftime("%d-%m-%Y"),
            "end_date": end_date.strftime("%d-%m-%Y"),
            "total_days": total_days,
            "usage_days": usage_days,
            "total_usage_days":total_usage_days
        })
    except Exception as e:
        return jsonify({"error": f"An error occurred: {e}"}), 500
    


@app.route('/chart-data/<hospital_id>', methods=['GET'])
def get_chart_data(hospital_id):
    file_header_Date = 'Date'
    file_header_MoveTime = 'MoveTime'
    try:
        if LOGIN_PLACE == admin_login:
            config_file = os.path.join(path_r,placeinfo.get(hospital_id), hospital_id, DEVICE_NAME,file_name_configdata)
            ext_file = os.path.join(path_r,placeinfo.get(hospital_id), hospital_id, DEVICE_NAME, "sessions/extdata.csv")
        else:
            config_file = os.path.join(path_r,LOGIN_PLACE, hospital_id, DEVICE_NAME, file_name_configdata)
            ext_file = os.path.join(path_r,LOGIN_PLACE, hospital_id, DEVICE_NAME, "sessions/extdata.csv")
        ext_data = pd.read_csv(ext_file)
      
        config_data = pd.read_csv(config_file)
      

        # Parse dates using the correct format
        start_date = datetime.strptime(config_data[file_header_startDate].iloc[-1], '%d-%m-%Y')
        end_date = datetime.strptime(config_data[file_header_endDate].iloc[-1], '%d-%m-%Y')

        # print(f"Start Date: {start_date}, End Date: {end_date}")
        current_date = datetime.now().date()

        date_range = [start_date + timedelta(days=i) for i in range((end_date - start_date).days + 1)]
        current_date_range = [date for date in date_range if date.date() <= current_date]

        ext_data[file_header_DateTime] = pd.to_datetime(ext_data[file_header_DateTime], format='%d-%m-%Y %H:%M:%S')
        ext_data[file_header_Date] = ext_data[file_header_DateTime].dt.date

        # Aggregate session durations by date
        session_duration_by_date = ext_data.groupby(file_header_Date)[file_header_MoveTime].sum() / 60
        # print(session_duration_by_date)

        # Ensure all dates in date_range are included, even if they are missing in ext_data
        labels = [date.strftime('%Y-%m-%d') for date in date_range]
        line_data = [
            session_duration_by_date.get(date.date(), 0)  # Fill with 0 if date is missing
            for date in current_date_range
        ]
        # print("lD :", line_data)

        # Prepare bubble data with session durations greater than 0
        bubble_data = [
            {"x": date.strftime('%Y-%m-%d'), "y": session_duration_by_date.get(date.date(), 0), "r": 10}
            for date in date_range  # Include all dates, even those with 0 session duration
        ]
        # print(bubble_data)

        # Determine y-value for the horizontal bar line
        horizontal_line_y = get_time(config_file) if DEVICE_NAME == pluto_lable else 60

        # Add horizontal line data
        horizontal_line_data = [{"x": label, "y": horizontal_line_y} for label in labels]

        # Prepare chart data for response
        chart_data = {
            "labels": labels,
            "datasets": [
                {
                    "label": "Session Duration",
                    "data": line_data,
                    "borderColor": "navy",
                    "backgroundColor": None,
                    "type": "line",
                    "fill": True,
                },
                {
                    "label": "Session Bubble",
                    "data": bubble_data,
                    "backgroundColor": "rgba(46, 139, 87, 0.6)",
                    "hoverBackgroundColor": "rgba(46, 139, 87, 0.8)", 
                    "type": "bubble",
                },
                {
                    "label": "Target Line",
                    "data": horizontal_line_data,
                    "borderColor": "red",
                    "borderDash": [10, 5],
                    "type": "line",
                    "fill": False,
                }
            ]
        }
        
        return jsonify(chart_data)

    except FileNotFoundError as fnf_error:
        print(f"File not found: {fnf_error}")
        return jsonify({"error": "Configuration or data file missing."}), 500
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

def get_time(address):
    config_data = pd.read_csv(address)
    if DEVICE_NAME == pluto_lable:
        time_value = int(config_data['time'].iloc[-1])
    else:
        time_value = 60
    return time_value  # return the actual value, not jsonify


@app.route('/fetch-mechanism-data/<hospital_id>/<selected_date>', methods=['GET'])
def fetch_mechanism_data(hospital_id, selected_date):
    try:
        # Construct the file path for the selected date
        # print("Selected date:", selected_date)
        file_header_Movement =  "Movement" 
        file_header_mechanism = "Mechanism"
        file_header_GameDuration = 'GameDuration'
        if LOGIN_PLACE == admin_login:
            date_file = os.path.join(path_r,placeinfo.get(hospital_id), hospital_id, DEVICE_NAME, folder_name_Dates, f"{selected_date}.csv")
        else:
             date_file = os.path.join(path_r,LOGIN_PLACE, hospital_id, DEVICE_NAME, folder_name_Dates, f"{selected_date}.csv")
        # print(DEVICE_NAME)
        # date_data = read_csv_via_aws_cli(f's3://{bucketName}/{hospital_id}/{DEVICE_NAME}/Dates/{selected_date}.csv')
        date_data = pd.read_csv(date_file)
       
        # print(data)
        mechanism_duration = date_data.groupby(file_header_mechanism if DEVICE_NAME == pluto_lable else file_header_Movement)[file_header_GameDuration].sum().reset_index()

        # Prepare data for frontend
        mechanisms = mechanism_duration[file_header_mechanism if DEVICE_NAME == pluto_lable else file_header_Movement].tolist()
        durations = mechanism_duration[file_header_GameDuration].tolist()

       # Static mechanism lists based on device type
        if DEVICE_NAME == pluto_lable:
            static_mechanisms = pluto_mechanism
        elif DEVICE_NAME == mars_lable:
            static_mechanisms = mars_mechanism
        else:
            return jsonify({"error": "Invalid device type"}), 400

        # Ensure all mechanisms (PLUTO/MARS) are present, even if they don't exist in the data (fill with 0 if necessary)
        final_mechanisms = static_mechanisms
        final_durations = [durations[mechanisms.index(mechanism)] if mechanism in mechanisms else 0 for mechanism in static_mechanisms]


        # Read the last line of the configuration file for lines
        if LOGIN_PLACE == admin_login:
            config_file_path = os.path.join(path_r,placeinfo.get(hospital_id), hospital_id, DEVICE_NAME,file_name_configdata)
        else:
            config_file_path = os.path.join(path_r,LOGIN_PLACE, hospital_id, DEVICE_NAME, file_name_configdata)
        
        try:
               
                config_data = pd.read_csv(config_file_path)
                
                # Ensure that the mechanism columns match the static mechanism list
                config_values = {}
                for mechanism in final_mechanisms:
                    if mechanism in config_data.columns:
                        config_values[mechanism] = int(config_data[mechanism].iloc[-1])
                    else:
                        config_values[mechanism] = 0

                lines = [config_values.get(mechanism, 0) for mechanism in final_mechanisms]
        except Exception as e:
                print(f"Error reading config file: {e}")
                lines = [0 for _ in final_mechanisms]


        # Prepare chart data
        chart_datax = {
            'mechanisms': final_mechanisms,
            'durations':final_durations ,
            'lines': lines 
        }
        # print("Prepared Chart Data:", chart_datax)
        return jsonify(chart_datax)

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    # Get the folder where the current Python script is running
    tempPath = os.path.dirname(os.path.abspath(__file__))
    # path_r = os.path.join(tempPath,"Homer-Data")
    # pathCsv= os.path.join(path_r, "PlutoUserDetails.csv")
    global LOGIN_PLACE
    # print(path_r)

    # app.run(debug=True)
    app.run(host="0.0.0.0", port=5000, debug=True)