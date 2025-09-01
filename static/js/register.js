
//imports
import { getUserID,DeviceName} from "./user.js";
import { LOGINPLACE } from "./login.js";
import { logActivity } from "./api.js";

const plutoSection = document.getElementById("plutoMechanisms");
const marsSection = document.getElementById("marsMovements");
const plutoInputs = document.getElementById("plutoInputs");
const marsInputs = document.getElementById("marsInputs");
const form1 = document.querySelector(".form1");
const form2 = document.querySelector(".form2");
const createBtn = document.querySelector(".create");
const backBtn = document.querySelector(".back");
const submit_register = document.querySelector(".submit-register");

submit_register.addEventListener("click",function(){
        submitRegistration()
       });
document.getElementById("groupSelect").addEventListener("change", function () {
                handleGroupChange(this.value);
            });
// document.getElementById("selectDevice").addEventListener("change", function () {
//                 handleDeviceChange(this.value)
//             });

createBtn.addEventListener("click",()=>{
   const hospitalId = document.getElementById('hospitalId').value.trim();
    const username = hospitalId;
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;
    const age = document.getElementById('age').value.trim();
    const location = document.getElementById('location').value;
    const group = document.getElementById('groupSelect').value;

    // Basic validation
    if (!username || !hospitalId || !startDate || !endDate || !age || !location || !group) {
        console.log(username,hospitalId,startDate,endDate,age,location,trainingSide,group)
        alert("Please fill all required fields.");
        return;
    }
    form1.classList.add("hidden")
    createBtn.classList.add("hidden")
    form2.classList.remove("hidden")
    backBtn.classList.remove("hidden")
    submit_register.classList.remove("hidden")
    handleDeviceChange()
})

backBtn.addEventListener("click",()=>{
    form2.classList.add("hidden");
    form1.classList.remove("hidden")
    createBtn.classList.remove("hidden")
    submit_register.classList.add("hidden")
})
export function openRegisterationForm() {
            
            document.getElementById("modal-register").classList.remove("hidden");
            form1.classList.remove("hidden")
            submit_register.classList.add("hidden")
            // Set default start & end dates
            const today = new Date();
            
            const startDate = today.toISOString().split('T')[0];
            const endDate = new Date(today.setDate(today.getDate() + 30)).toISOString().split('T')[0];
            
            document.getElementById("startDate").value = startDate;
            document.getElementById("endDate").value = endDate;
            document.getElementById('location').value = LOGINPLACE;
        }
export function submitRegistration() {
    // Collect basic user info
   
    const hospitalId = document.getElementById('hospitalId').value.trim();
    const username = hospitalId;
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;
    const age = document.getElementById('age').value.trim();
    const location = document.getElementById('location').value;
    const trainingSide = document.getElementById('trainingSide').value;
    const group = document.getElementById('groupSelect').value;
    //const device = document.getElementById('selectDevice').value;

    // Basic validation
    if (!username || !hospitalId || !startDate || !endDate || !age || !location || !group) {
        console.log(username,hospitalId,startDate,endDate,age,location,trainingSide,group)
        alert("Please fill all required fields.");
        return;
    }

    const registrationData = {
        username,
        hospitalId,
        startDate,
        endDate,
        age: Number(age),
        location,
        trainingSide,
        group,
        // device: group === 'experimental' ? device : null,
        prescribedTimesPluto: [],
         prescribedTimesMars: [],
      
    };
    let totaltime = 0;
    if (group === "experimental") {
        // if (!device) {
        // alert("Please select a device.");
        // return;
        // }
        if (!trainingSide) {
        alert("Please select a trainingside.");
        return;
        }

       
        const mechanismLabels = ["WFE", "WUD", "FPS", "HOC", "FME1", "FME2"];
        
            for (let index = 0; index < mechanismLabels.length; index++) {
                const label = mechanismLabels[index];
                const input = document.querySelector(`#mech${index + 1}`);
                const time = Number(input?.value);

                // Validation: must be a positive number
                if (!input?.value || isNaN(time)) {
                    alert(`Please enter a valid time for ${label}`);
                    return; // Stop execution if invalid
                }
                
                registrationData.prescribedTimesPluto.push({
                    mechanism: label,
                    time
                });
                totaltime+=time
            }
        
         // Check if total time exceeds 60
        if (totaltime > 60) {
            alert("Total prescribed time (pluto) should not exceed 60 minutes.");
            registrationData.prescribedTimesPluto = []; // Optional: reset if needed
            return;
        }
        // console.log("Collected Data:", registrationData);
        // registerNewUser(registrationData)
        // registrationData.prescribedTimes = [];
        // device = "Mars"
        totaltime = 0;
            const movementLabels = ["SFE", "SABAD", "ELFE"];
            for (let index = 0; index < movementLabels.length; index++) {
                const label = movementLabels[index];
                const input = document.querySelector(`#movement${index + 1}`);
                const time = Number(input?.value);

                if (!input?.value || isNaN(time)) {
                    alert(`Please enter a valid time for ${label}`);
                    return; // Stop execution if invalid
                }

                registrationData.prescribedTimesMars.push({
                    movement: label,
                    time
                });
                totaltime+=time
            }
         
        // Check if total time exceeds 60
        if (totaltime > 60) {
            alert("Total prescribed time (mars) should not exceed 60 minutes.");
            registrationData.prescribedTimesMars= []; // Optional: reset if needed
            return;
        }
        // console.log("Collected Data:", registrationData);
        //  registerNewUser(registrationData)
}

    // ✅ Here you can send data to backend or log it
    console.log("Collected Data:", registrationData);
    // alert("Registration submitted successfully!");
    registerNewUser(registrationData)
    
}
  

export function closeRegistrationForm() {
    document.getElementById('modal-register').classList.add('hidden');
    resetRegistrationForm()
    } 

export   function handleGroupChange(value) {
   
    if (value === "experimental") {
    
        submit_register.classList.add("hidden")
        createBtn.classList.remove("hidden")
    } else {
       
        submit_register.classList.remove("hidden")
        createBtn.classList.add("hidden");
        
    }
}

function handleDeviceChange() {

        // Hide both by default
        plutoSection.classList.add("hidden");
        marsSection.classList.add("hidden");
        plutoInputs.innerHTML = "";
        marsInputs.innerHTML = "";


        plutoSection.classList.remove("hidden");

        const mechanismNames = ["WFE", "WUD", "FPS", "HOC", "FM1", "FM2"];

        mechanismNames.forEach((label, i) => {
        const wrapper = document.createElement("div");
        wrapper.className = "input-with-label";

        const lbl = document.createElement("label");
        lbl.textContent = `${label} Time [min]`;
        lbl.setAttribute("for", `mech${i + 1}`);

        const input = document.createElement("input");
        input.type = "number";
        input.name = `mech${i + 1}`;
        input.id = `mech${i + 1}`;
        input.placeholder = `${label} Time`;

        wrapper.appendChild(lbl);
        wrapper.appendChild(input);
        plutoInputs.appendChild(wrapper);
        });
   
        marsSection.classList.remove("hidden");

        const movementNames = ["SFE", "SABAD", "ELFE"];

        movementNames.forEach((label, i) => {
        const wrapper = document.createElement("div");
        wrapper.className = "input-with-label";

        const lbl = document.createElement("label");
        lbl.textContent = `${label} Time`;
        lbl.setAttribute("for", `movement${i + 1}`);

        const input = document.createElement("input");
        input.type = "number";
        input.name = `movement${i + 1}`;
        input.id = `movement${i + 1}`;
        input.placeholder = `${label} Time`;

        wrapper.appendChild(lbl);
        wrapper.appendChild(input);
        marsInputs.appendChild(wrapper);
        });
  
    
}
function resetRegistrationForm() {
    document.querySelectorAll('#modal-register input, #modal-register select').forEach(el => el.value = '');
    // document.getElementById('deviceSection').classList.add('hidden');
    form2.classList.add("hidden")
    document.getElementById('plutoMechanisms').classList.add('hidden');
    document.getElementById('marsMovements').classList.add('hidden');
    document.getElementById('plutoInputs').innerHTML = '';
    document.getElementById('marsInputs').innerHTML = '';
}

export function registerNewUser(userData) {
            $.ajax({
                url: '/register_new_user',
                type: 'POST',
                contentType: 'application/json',         // Tell server you're sending JSON
                data: JSON.stringify(userData),          // Convert JS object to JSON
                success: function(response) {
                    console.log("User registered successfully:", response);
                    closeRegistrationForm()
                    resetRegistrationForm();
                    alert("User registered!");
                    getUserID(DeviceName,LOGINPLACE)
                    // console.log(response.userids)
                    // Optional: Reset form and close modal
                    logActivity("NEW USER REGISTERD",JSON.stringify(userData))
                },
                error: function(err) {
                    logActivity("REGISTRATION FAILED",JSON.stringify(userData))
                    console.error("Registration failed:", err);
                    alert("Registration failed. Please try again.");
                }
        });

 }