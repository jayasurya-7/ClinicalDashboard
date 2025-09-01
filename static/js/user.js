
import { fetchUserIds,fetchUserDataAPI,fetchHospitalDetailsAPI, logActivity } from './api.js';
import { renderPieChart ,destroyChart} from './charts.js';
import {devChart} from'./devchart.js'
import {updateLabels,updateDataInAWS} from './aws.js'
export var userID;
export var DeviceName;
export var userRole;
export const containereditable = document.getElementById("editableFieldsContainer");

export async function getUserID(search_term, LOGINPLACE) {
    console.log("Fetching for:", search_term);
    DeviceName = search_term;
    let previouslySelectedItem = null;
    const suggestionsDiv = document.getElementById('suggestions');
    const logincontainor = document.getElementById("login-containor");

    try {
        const response = await fetchUserIds(search_term, LOGINPLACE);
        const hospitalInfo = response.hospital_info;

        logincontainor.style.display = "none";
        suggestionsDiv.innerHTML = '';

        hospitalInfo.forEach(hospital => {
            const suggestionItem = document.createElement('div');
            suggestionItem.classList.add('suggestion-item');
            suggestionItem.innerHTML = `
                ${hospital.HospitalID} - 
                <span class="${hospital.Status.toLowerCase()}">${hospital.Status}</span>
            `;

            setRoleColorStyle(suggestionItem, hospital.role);

            suggestionItem.addEventListener('click', () => {
                if (previouslySelectedItem) {
                    resetRoleColor(previouslySelectedItem, sessionStorage.getItem("role"));
                }

                suggestionItem.style.backgroundColor = '#193d58';
                suggestionItem.style.color = '#fff';
                sessionStorage.setItem('role', hospital.role);
                userRole = hospital.role
                if (hospital.role === "Controller") {
                    suggestionItem.style.backgroundColor = 'rgb(110, 197, 244)';
                    suggestionItem.style.color = 'black';
                } else if (hospital.role === "not_activated") {
                    suggestionItem.style.backgroundColor = 'rgb(250, 59, 59)';
                    suggestionItem.style.color = 'black';
                }

                previouslySelectedItem = suggestionItem;

                // Hide unnecessary sections
                document.getElementById("session-charts-container").style.display = "none";
                document.querySelector(".mechChart").style.display = "none";
                document.getElementById("editableFieldsContainer").style.display = "none";

                if (hospital.role !== "not_activated") {
                    fetchHospitalDetails(hospital.HospitalID);
                    userID = hospital.HospitalID;
                }
            });

            suggestionsDiv.appendChild(suggestionItem);
        });
    } catch (err) {
        console.error("Error during getUserID:", err);
    }
}

function setRoleColorStyle(element, role) {
    if (role === "Controller") {
        element.style.backgroundColor = 'rgb(143, 204, 247)';
        element.style.color = 'black';
    } else if (role === "not_activated") {
        element.style.backgroundColor = 'rgb(250, 132, 96)';
        element.style.color = 'black';
    }
}

function resetRoleColor(element, role) {
    if (role === "Controller") {
        element.style.backgroundColor = 'rgb(160, 208, 252)';
        element.style.color = 'black';
    } else if (role === "not_activated") {
        element.style.backgroundColor = 'rgb(250, 132, 96)';
        element.style.color = 'black';
    } else {
        element.style.backgroundColor = '';
        element.style.color = '';
    }
}

export async function fetchHospitalDetails(hospitalID) {
    logActivity("CHECKED ON THIS PATIENT DETIALS",{"USER ID":hospitalID,"DEVICE":DeviceName})
    const role = sessionStorage.getItem("role");

    const HospitalDetailsContainer = document.getElementById("detailsForm");
    const deviceCharts = document.querySelector(".deviceChart");
    const mechanismChart = document.querySelector(".mechChart");
    const containereditable = document.getElementById("editableFieldsContainer");
    const PatientDetailscontainer = document.getElementById("homerUserDetails");
    const actigraph = document.getElementById("actigraph");
    const device = document.getElementById("device");

    [HospitalDetailsContainer, deviceCharts, containereditable, PatientDetailscontainer].forEach(el => {
        el.classList.remove("blocked-view");
        el.style.display = "block";
    });

    mechanismChart.style.display = "none";
    containereditable.style.display = "none";
    actigraph.style.display = "block";
   
    if (role === "Controller") {
        [HospitalDetailsContainer, deviceCharts, containereditable, PatientDetailscontainer].forEach(el => {
            el.classList.add("blocked-view");
        });

        document.getElementById("last-modified-label-left").textContent = "🔃Loading..";
        document.getElementById("last-modified-label-right").textContent = "🔃Loading..";
        
        updateLabels(userID,DeviceName)
        
        return;
    }

    device.innerText = DeviceName;

    try {
        const data = await fetchHospitalDetailsAPI(hospitalID);

        if (data.error) {
            alert(data.error);
            return;
        }

        document.getElementById('totalDays').value = data.total_days;
        document.getElementById('usageDays').value = data.usage_days;
        document.getElementById('totalusageDays').value = data.total_usage_days;

        destroyChart();
        renderPieChart(data.usage_days, data.total_days - data.usage_days);

        fetchUserData(hospitalID,DeviceName);
        devChart(hospitalID);

    } catch (error) {
        console.error('AJAX Error:', error);
        alert("Failed to load hospital details.");
    }
}

   

export async function fetchUserData(name, deviceName) {
    try {
        const response = await fetchUserDataAPI(name, deviceName);
        const container = document.getElementById("homerUserDetails");
        const role = sessionStorage.getItem("role");
        const warningModal = document.getElementById("warningModal");
        const warningText = document.getElementById("warningText");
        const confirmEditButton = document.getElementById("confirmEdit");
        const cancelEditButton = document.getElementById("cancelEdit");
        DeviceName = deviceName;
        if (role === "Controller") {
            const editBtn = document.getElementById("editconfig");
            if (editBtn) editBtn.style.display = "none";
        }

        if (response.status === "success") {
            const header = response.data.header;
            const lastRow = response.data.last_row;

            container.style.display = "block";

            const prescribedKeys = ["sabdu", "sfe", "elfe", "wfe", "wurd", "fps", "fme1", "fme2", "hoc"];

            const headerHTML = header.map((key, index) => {
                if (prescribedKeys.includes(key.toLowerCase())) return '';
                let value = lastRow[index];
                if (key.toLowerCase() === "usehand") {
                    const hand = Number(value);
                    value = hand === 1 ? "Right Hand" : hand === 2 ? "Left Hand" : value;
                }
                return `
                    <div class="form-row-detials">
                        <label class="form-label">${key.toUpperCase()}</label>
                        <label class="form-input">${value}</label>
                    </div>
                `;
            }).join("");

            const prescribedHTML = header
                .filter(key => prescribedKeys.includes(key.toLowerCase()))
                .map(key => {
                    const value = lastRow[header.indexOf(key)];
                    return `
                        <div class="form-row-detials">
                            <label class="form-label">${key.toUpperCase()}</label>
                            <label class="form-input">${value}</label>
                        </div>
                    `;
                }).join("");

            container.innerHTML = `
                <div class="form-layout">
                    <h2 class="form-heading">Patient Details</h2>
                    ${headerHTML}
                    <div class="form-heading">Prescribed Time for Movements(min)</div>
                    ${prescribedHTML}
                    <div class="form-actions">
                        <span id="last-modified-label" style="margin-right: auto; margin-top: 10px; font-weight: bold; color: #fff;">☁️Last Modified: --</span>
                        <button id="editconfig" class="btn btn-success">CHANGE THERAPY PLAN</button>
                    </div>
                </div>
            `;

            document.getElementById("last-modified-label-left").textContent = "🔃Loading..";
            document.getElementById("last-modified-label-right").textContent = "🔃Loading..";

            updateLabels(userID,DeviceName)

            const editBtn = document.getElementById("editconfig");
            if (editBtn) {
                editBtn.addEventListener("click", () => {
                    const dateField = lastRow[header.indexOf("Date")];
                    const parsedDate = parseCustomDate(dateField);
                    const currentDate = new Date();

                    if (!isNaN(parsedDate)) {
                        const diffDays = (currentDate - parsedDate) / (1000 * 60 * 60 * 24);
                        if (diffDays < 28) {
                            warningText.innerText = `Configuration is up to date. Last updated at ${parsedDate.toDateString()}. Do you want to continue?`;
                            warningModal.style.display = "flex";
                        } else {
                            container.style.display = "none";
                            createEditableFields(lastRow, header);
                        }
                    } else {
                        console.error("Invalid date format:", dateField);
                    }

                    confirmEditButton.onclick = () => {
                        container.style.display = "none";
                        warningModal.style.display = "none";
                        createEditableFields(lastRow, header);
                    };

                    cancelEditButton.onclick = () => {
                        container.style.display = "block";
                        warningModal.style.display = "none";
                        
                    };
                });
            }
        } else {
            alert("Error: " + response.message);
        }
    } catch (error) {

        alert("Failed to load user data."+error);
    }
}

function parseCustomDate(dateStr) {
    const [day, month, year] = dateStr.split('-').map(Number);
    return new Date(year, month - 1, day);
}
function createEditableFields(rowData, headers) {
        containereditable.style.display = "block";
        containereditable.innerHTML = "";
    
        const formatDate = (date) => {
            const day = String(date.getDate()).padStart(2, '0');
            const month = String(date.getMonth() + 1).padStart(2, '0');
            const year = date.getFullYear();
            return `${day}-${month}-${year}`; 
        };
    
        const currentDate = formatDate(new Date());
        const endDate = new Date();
        endDate.setDate(endDate.getDate() + 28);
        const formattedEndDate = formatDate(endDate);
    
        rowData[headers.indexOf("Date")] = currentDate;
        rowData[headers.indexOf("Startdate")] = currentDate;
        rowData[headers.indexOf("end")] = formattedEndDate;
    
        const nonEditableFields = [
            "date", "name", "startdate", "end", "age", "time",
            "hospitalnumber", "usehand", "upperarmlength",
            "forearmlength", "trainingside", "location","group"
        ];
    
        const timeIndex = headers.findIndex(h => h.toLowerCase() === "time");
    
        containereditable.innerHTML = `
          <div class="form-layout">
            <h3 class="form-heading">Edit Mechanism Durations</h3>
            
            ${headers
                .filter(header => !nonEditableFields.includes(header.toLowerCase()))
                .map((header) => {
                    const value = rowData[headers.indexOf(header)] || "";
                    return `
                      <div class="form-row-detials">
                        <label class="editable-label">${header}</label>
                        <input type="number" class="editable-input mechanism-input" value="${value}" min="0" />
                      </div>
                    `;
                })
                .join("")}
    
            <div class="form-row-detials">
                <label class="editable-label">time</label>
                <input type="text" id="totalTimeDisplay" class="editable-input" value="${rowData[timeIndex]}" readonly />
            </div>
    
            <div class="form-actions">
              <button id="saveChangesButton" class="btn btn-success">Save Changes</button>
              <button id="cancelButton" class="btn btn-danger">Cancel</button>
            </div>
            <div id='statusmessage'></div>
          </div>
        `;
    
        // Auto-calculate and update total time
        function updateTotalTime() {
            const inputs = document.querySelectorAll(".mechanism-input");
            let total = 0;
            inputs.forEach(input => {
                const val = parseFloat(input.value);
                if (!isNaN(val)) total += val;
            });
    
            // Update time in both UI and rowData
            document.getElementById("totalTimeDisplay").value = total;
            if (timeIndex !== -1) {
                rowData[timeIndex] = total;
            }
        }
    
        // Attach real-time update listener
        document.querySelectorAll(".mechanism-input").forEach(input => {
            input.addEventListener("input", updateTotalTime);
        });
    
        document.getElementById("cancelButton").addEventListener("click", () => {
            containereditable.style.display = "none";
            fetchUserData(userID, DeviceName);
            // PatientDetailscontainer.style.display = "block";
        });
    
        document.getElementById("saveChangesButton").addEventListener("click", () => {
            const formInputs = document.querySelectorAll(".editable-input");
            const editableheaders = document.querySelectorAll(".editable-label");
            const headerTexts = Array.from(editableheaders).map(label => label.textContent);
            let isValid = true;
            const updatedData = { ...rowData };
    
            formInputs.forEach((input, index) => {
                const header = headerTexts[index];
                if (header.toLowerCase() === "time") return; // skip time field validation
    
                if (input.value.trim() === "") {
                    isValid = false;
                    input.style.border = "2px solid red";
                    let errorMessage = input.nextElementSibling;
                    if (!errorMessage || !errorMessage.classList.contains("error-message")) {
                        errorMessage = document.createElement("span");
                        errorMessage.classList.add("error-message");
                        errorMessage.textContent = "This field is required";
                        input.parentElement.appendChild(errorMessage);
                    }
                } else {
                    input.style.border = "";
                    updatedData[headers.indexOf(header)] = input.value;
                    let errorMessage = input.nextElementSibling;
                    if (errorMessage && errorMessage.classList.contains("error-message")) {
                        errorMessage.remove();
                    }
                }
            });
    
            if (isValid) {
                updatedData[timeIndex] = document.getElementById("totalTimeDisplay").value;
                console.log("Updated Data:", updatedData);
                updateDataInAWS(updatedData);
            } else {
                alert("Please fill in all required fields.");
            }
        });
    }
