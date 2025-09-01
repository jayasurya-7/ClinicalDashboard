
import { validateLoginAPI , logActivity} from "./api.js";
import { getUserID } from "./user.js"; 

//variables
export var LOGINPLACE
export var LOGINID
var DEVICE_NAME = "Pluto"
const registerBtn = document.querySelector(".registerBtn")

export async function checkLogin(loginid, password) {

    const trimmedId = loginid.trim();
    const trimmedPwd = password.trim();

    if (!trimmedId || !trimmedPwd) {
        showWarning("Login ID and Password cannot be empty.");
        return;
    }

    try {
        const data = await validateLoginAPI(trimmedId, trimmedPwd);

        if (data.status === "success") {
            document.getElementById("login-containor").style.display = "none";
            document.getElementById("dashboard-content").style.display = "block";

            LOGINPLACE = data.place;
            LOGINID = trimmedId;
            if (LOGINPLACE === "admin") {
                registerBtn.classList.add("hidden");
            } else {
                registerBtn.classList.remove("hidden");
            }
            sessionStorage.setItem("loginid", data.loginid);
            getUserID(DEVICE_NAME, LOGINPLACE);
            logActivity("user Logged on",{"loginID":trimmedId,"Password":trimmedPwd,"location":LOGINPLACE})
        } else {
            logActivity("user Login faild",{"loginID":trimmedId,"Password":trimmedPwd,"location":LOGINPLACE})
             inializelogin(); // maybe move to login.js if needed
            showWarning(data.message);
        }
    } catch (error) {
        console.error("Login error:", error);
        showWarning("Unable to login. Try again later.");
    }
}
function inializelogin(){
    logincontainor.style.display="flex";
}
function showWarning(message) {
      alert(message)
    }
