
import { LOGINID } from "./login.js";
import { userID,DeviceName} from "./user.js";


export async function validateLoginAPI(loginid, password) {
    const trimmedId = loginid.trim();
    const trimmedPwd = password.trim();

    const response = await fetch("/validate_login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ loginid: trimmedId, password: trimmedPwd })
    });

    return await response.json();
}

export async function fetchUserIds(search_term, loginid) {
    try {
        const response = await $.ajax({
            url: '/get_userId',
            type: 'POST',
            data: { search_term, LoginId: loginid }
        });
        return response;
    } catch (error) {
        console.error("Error fetching user IDs:", error);
        throw error;
    }
}

export function fetchHospitalDetailsAPI(hospitalID) {
    return $.ajax({
        url: `/get_hospital_details/${hospitalID}`,
        type: 'GET',
        dataType: 'json',
    });
}

export function logActivity(action, data = {}) {
            fetch('/track-activity', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    timestamp: new Date().toISOString(),
                    user_id: LOGINID,
                    action: action,
                    data: data,
                    
                })
            });
}


export async function fetchUserDataAPI(name, deviceName) {
    try {
        const response = await $.ajax({
            url: '/get_user_data',
            type: 'POST',
            data: {
                Name: name,
                devicename: deviceName
            }
        });
        return response;
    } catch (error) {
        console.error("Fetch User Data Error:", error);
        throw error;
    }
}

export async function fetchActilifeLastModifiedTime(userName,useHand){


        const response = await $.ajax({
            url: '/get_last_modified_Actilife',
            type: 'POST',
            data: {
                Name: userName,
                Hand: useHand
            }
        });
      
        return response;

}
export async function fetchConfigLastModifiedTime(userName,DeviceName){
    try{
       const response = await $.ajax({
        url:"/get_last_modified",
        type:'POST',
        data :{
            Name: userName,
            devicename:DeviceName
        }
       }) ;
      
       return response

    }catch(err){
            console.log("fetch error in config lastModified time -- aws"+err);
            
    }
}
export async function uploadDataInAWS(updatedRowData){
    try{
        const response =   $.ajax({
            url: '/update_data_in_aws',
            type: 'POST',
            data: {
                updatedData: Object.values(updatedRowData), // Send the updated row data
                userName: userID,
                deviceName: DeviceName
            }
        })
        return response;
    }catch(err){
        console.log("faildToUpload data in aws(while updating config file)"+err);
   
    }
   
}
export function check(){
 console.log("checkapii call working");
   return "check"
}
