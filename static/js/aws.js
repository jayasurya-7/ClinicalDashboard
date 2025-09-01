import{fetchActilifeLastModifiedTime,fetchConfigLastModifiedTime,uploadDataInAWS} from './api.js'
import { userRole,userID,DeviceName,containereditable,fetchUserData} from './user.js'


export async function updateLabels(userID, deviceName) {
    try {
        
  
        const leftData = await fetchActilifeLastModifiedTime(userID, "Left");
        
        const rightData = await fetchActilifeLastModifiedTime(userID, "Right");
    
        $('#last-modified-label-left').text(
            leftData.status === 'success'
                ? `☁️✅Last Data Updated: ${leftData.last_modified}`
                : "🔎NO-DATA-FOUND"
        );

        $('#last-modified-label-right').text(
            rightData.status=== 'success'
                ? `☁️✅Last Data Updated: ${rightData.last_modified}`
                : "🔎NO-DATA-FOUND"
        );
        if(userRole === "experimental"){
            getConfigLastModifyTime();
        }
   
    } catch (err) {
          
        console.log("🔴 Error updating last modified labels", err);
    }
}

async function getConfigLastModifyTime(){
    const configData = await fetchConfigLastModifiedTime(userID,DeviceName);
           
            $('#last-modified-label').text(
                configData.status === 'success'
                    ? `☁️✅Last Modified: ${configData.last_modified}`
                    : "🔎NO-DATA-FOUND"
            );

}
export async function updateDataInAWS(updatedRowData) {

    const response = await uploadDataInAWS(updatedRowData)
     try{
        if (response.status === "success") {
        showUploadStatus("Changes saved successfully!", "success");
        containereditable.style.display = "none";
        fetchUserData(userID, DeviceName);
        getConfigLastModifyTime();

    } else {

        showUploadStatus("Failed to upload data to AWS.", "error");

    }
     } catch(err){
        console.log("error while updloading data to aws"+err)
        showUploadStatus("Try Again,Check Network connection","error")
     }    
    
     
    }

    function showUploadStatus(message, type) {
       
        const statusContainer = document.getElementById("statusmessage");

        if (statusContainer) {
            statusContainer.textContent = message;
            statusContainer.style.color = "white"
            statusContainer.style.backgroundColor = type === "success" ? "green" : "red";
            if (type === "success" || type === "error") {
                setTimeout(() => {
                   statusContainer.add.classList(".hidden");
                }, 3000);
            }

        }
    }


