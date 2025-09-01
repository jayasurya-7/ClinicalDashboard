

//loginid is a login place //manipal/ludiana/Ranipet
import { checkLogin,LOGINPLACE} from "./js/login.js";
import {getUserID} from './js/user.js'
import { openRegisterationForm,closeRegistrationForm } from './js/register.js';
var DeviceName;
$(document).ready(function () {
   
   
    const PatientDetailscontainer = document.getElementById("homerUserDetails");// userdetials
    const containereditable = document.getElementById("editableFieldsContainer");

    const HospitalDetailsContainer = document.getElementById("detailsForm");
    const actigraph = document.getElementById("actigraph");
    const create = document.getElementById("create");
    const registerBtn = document.querySelector(".registerBtn")
    const registerclBtn = document.querySelector(".close-btn")
   
    const sessionCharts= document.getElementById("session-charts-container");
    const deviceCharts= document.querySelector(".deviceChart");
    const mechanismChart= document.querySelector(".mechChart");
    
    const loginbtn = document.getElementById("loginbtn")
    const mars = document.querySelector(".mars");
    const pluto = document.querySelector(".pluto")
   

    pluto.style.backgroundColor = "#2f6690"
    mars.style.backgroundColor = "#3a7ca5"
  document.getElementById("loginbtn").addEventListener("click", function () {checkLogin()
  });
 
    pluto.addEventListener("click",()=>{
        PatientDetailscontainer.style.display = "none";
        HospitalDetailsContainer.style.display = "none";
        actigraph.style.display = "none";
        sessionCharts.style.display = "none";
        deviceCharts.style.display = "none";
        mechanismChart.style.display = "none";
        containereditable.style.display = "none"
        console.log("pluto clicked");
     
        DeviceName = "Pluto"
        getUserID(DeviceName,LOGINPLACE);
        pluto.style.backgroundColor = "#2f6690"
        mars.style.backgroundColor = "#3a7ca5"
        PatientDetailscontainer.style.backgroundColor = "#2f6690"
        HospitalDetailsContainer.style.backgroundColor = "#2f6690"
        actigraph.style.backgroundColor = "#2f6690"
        containereditable.style.backgroundColor = "#2f6690"
    })
    
    mars.addEventListener("click",()=>{
        console.log("mars clicked");
        containereditable.style.display = "none"
        PatientDetailscontainer.style.display = "none";
        HospitalDetailsContainer.style.display = "none";
        actigraph.style.display = "none";
        sessionCharts.style.display = "none";
        deviceCharts.style.display = "none";
        mechanismChart.style.display = "none";
        DeviceName = "Mars";
        getUserID(DeviceName,LOGINPLACE);
        pluto.style.backgroundColor = "#3a7ca5"
        mars.style.backgroundColor =  "#193d58"
        PatientDetailscontainer.style.backgroundColor = "#193d58"
        HospitalDetailsContainer.style.backgroundColor =  "#193d58"
        actigraph.style.backgroundColor =  "#193d58"
        containereditable.style.backgroundColor = "#193d58"
    })
        registerBtn.addEventListener("click",function(){
                containereditable.style.display = "none"
                PatientDetailscontainer.style.display = "none";
                HospitalDetailsContainer.style.display = "none";
                actigraph.style.display = "none";
                sessionCharts.style.display = "none";
                deviceCharts.style.display = "none";
                mechanismChart.style.display = "none";
               
                openRegisterationForm()
            
        });
       
        registerclBtn.addEventListener("click",function(){
            
            closeRegistrationForm()
        });
       
        loginbtn.addEventListener("click",()=>{
       const inputid =document.getElementById("loginId").value;
       const inputpw =document.getElementById("Password").value;
       checkLogin(inputid,inputpw);
      
      
    })
    create.addEventListener("click",()=>{
       
    })
     window.onload =()=>{
      initializelogin();
   
     } 
  });

function initializelogin(){
    logincontainor.style.display="flex";
}
 function logActivity(action, data = {}) {
            fetch('/track-activity', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    user_id: userId,
                    action: action,
                    data: data,
                    timestamp: new Date().toISOString()
                })
            });
}