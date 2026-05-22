document.addEventListener('DOMContentLoaded', () => {
    // Theme Toggle
    const themeToggle = document.getElementById('theme-toggle');
    const body = document.body;

    // Check saved theme
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        body.setAttribute('data-theme', savedTheme);
    }

    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            const currentTheme = body.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            body.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
        });
    }

    // Micro-interactions for buttons (Ripple effect)
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            let x = e.clientX - e.target.getBoundingClientRect().left;
            let y = e.clientY - e.target.getBoundingClientRect().top;
            
            let ripples = document.createElement('span');
            ripples.style.left = x + 'px';
            ripples.style.top = y + 'px';
            ripples.style.position = 'absolute';
            ripples.style.background = 'rgba(255,255,255,0.3)';
            ripples.style.transform = 'translate(-50%, -50%)';
            ripples.style.pointerEvents = 'none';
            ripples.style.borderRadius = '50%';
            ripples.style.animation = 'animate 1s linear';
            
            this.style.position = 'relative';
            this.style.overflow = 'hidden';
            this.appendChild(ripples);
            
            setTimeout(() => {
                ripples.remove();
            }, 1000);
        });
    });

    // Smart Background Polling for Live Database Updates
    // This checks for updates every 3 seconds without refreshing the page
    setInterval(() => {
        // Only poll if we are not interacting with forms/inputs to avoid losing focus
        if (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA' || document.activeElement.tagName === 'SELECT') {
            return;
        }

        fetch(window.location.href)
            .then(response => response.text())
            .then(html => {
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, 'text/html');
                
                // Define the containers that hold dynamic database data
                const updatableSelectors = ['.patient-grid', '.dashboard-grid', 'table tbody'];
                
                updatableSelectors.forEach(selector => {
                    const currentElements = document.querySelectorAll(selector);
                    const newElements = doc.querySelectorAll(selector);
                    
                    currentElements.forEach((currentEl, index) => {
                        const newEl = newElements[index];
                        if (newEl && currentEl.innerHTML !== newEl.innerHTML) {
                            currentEl.innerHTML = newEl.innerHTML;
                            // Re-initialize icons if new elements were added
                            if (typeof feather !== 'undefined') feather.replace();
                        }
                    });
                });
            })
            .catch(err => console.error("Polling error:", err));
    }, 3000);
});

// --- UI Components ---

// Toast Notifications
function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icon = type === 'success' ? 'check-circle' : 'alert-circle';
    const color = type === 'success' ? 'var(--soft-teal)' : '#e53935';
    
    toast.innerHTML = `
        <i data-feather="${icon}" style="color: ${color}"></i>
        <div style="font-weight: 500;">${message}</div>
    `;
    
    container.appendChild(toast);
    feather.replace();
    
    // Animate in
    setTimeout(() => toast.classList.add('show'), 10);
    
    // Remove after 3 seconds
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Modals
window.openModal = function(id) {
    document.getElementById(id).classList.add('active');
}

window.closeModal = function(id) {
    document.getElementById(id).classList.remove('active');
}

// --- Interactive Features ---

document.addEventListener('DOMContentLoaded', () => {
    
    // Add Pet Modal
    const btnAddPetModal = document.getElementById('btnAddPetModal');
    if (btnAddPetModal) {
        btnAddPetModal.addEventListener('click', () => openModal('addPetModal'));
    }

    // Add Pet Form Submit
    const addPetForm = document.getElementById('addPetForm');
    if (addPetForm) {
        addPetForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const data = {
                name: document.getElementById('petName').value,
                species: document.getElementById('petSpecies').value,
                age: document.getElementById('petAge').value,
                owner_id: document.getElementById('ownerId').value || null
            };
            
            fetch('/api/pets', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            })
            .then(res => res.json())
            .then(res => {
                if (res.success) {
                    showToast('Pet successfully added!', 'success');
                    closeModal('addPetModal');
                    addPetForm.reset();
                    // Live polling will auto-refresh the grid
                } else {
                    showToast('Failed to add pet: ' + res.message, 'error');
                }
            })
            .catch(err => showToast('Network Error', 'error'));
        });
    }

    // Book Appointment Form Submit
    const bookingForm = document.getElementById('bookingForm');
    if (bookingForm) {
        bookingForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const data = {
                pet_id: document.getElementById('bookPetId').value,
                vet_id: document.getElementById('bookVetId').value,
                datetime: document.getElementById('bookDateTime').value,
                reason: document.getElementById('bookReason').value
            };
            
            fetch('/api/appointments', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            })
            .then(res => res.json())
            .then(res => {
                if (res.success) {
                    showToast('Booking Confirmed!', 'success');
                    bookingForm.reset();
                } else {
                    showToast('Booking Failed: ' + res.message, 'error');
                }
            })
            .catch(err => showToast('Network Error', 'error'));
        });
    }

    // Vitals Form Submit
    const vitalsForm = document.getElementById('vitalsForm');
    if (vitalsForm) {
        vitalsForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const data = {
                pet_id: document.getElementById('vitalsPetId').value,
                notes: document.getElementById('vitalsNotes').value
            };
            
            fetch('/api/treatments', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            })
            .then(res => res.json())
            .then(res => {
                if (res.success) {
                    showToast('Vitals updated successfully!', 'success');
                    closeModal('historyModal');
                    vitalsForm.reset();
                } else {
                    showToast('Failed to update vitals: ' + res.message, 'error');
                }
            })
            .catch(err => showToast('Network Error', 'error'));
        });
    }
});

// Medical History logic
window.openHistoryModal = function(petId, petName) {
    document.getElementById('historyModalTitle').innerText = petName + "'s Medical History";
    document.getElementById('vitalsPetId').value = petId;
    document.getElementById('historyContent').innerHTML = '<p style="color: var(--text-muted); text-align: center;">Loading...</p>';
    
    openModal('historyModal');
    
    fetch('/api/pets/' + petId + '/history')
        .then(res => res.json())
        .then(res => {
            if (res.success) {
                const historyContainer = document.getElementById('historyContent');
                if (res.history.length === 0) {
                    historyContainer.innerHTML = '<p style="color: var(--text-muted); text-align: center;">No history found.</p>';
                    return;
                }
                
                historyContainer.innerHTML = '';
                res.history.forEach(item => {
                    const card = document.createElement('div');
                    card.style.background = 'rgba(255,255,255,0.05)';
                    card.style.padding = '1rem';
                    card.style.borderRadius = 'var(--border-radius)';
                    card.style.borderLeft = '4px solid var(--soft-teal)';
                    
                    card.innerHTML = `
                        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                            <strong>${item.date} at ${item.time}</strong>
                            <span style="color: var(--soft-teal)">$${item.cost}</span>
                        </div>
                        <p style="color: var(--text-muted); font-size: 0.9rem;">${item.description || 'No notes'}</p>
                    `;
                    historyContainer.appendChild(card);
                });
            } else {
                document.getElementById('historyContent').innerHTML = '<p style="color: #e53935; text-align: center;">Error loading history.</p>';
            }
        })
        .catch(err => {
            document.getElementById('historyContent').innerHTML = '<p style="color: #e53935; text-align: center;">Network error.</p>';
        });
}

// Doctor Profile & Schedule logic
window.openDoctorModal = function(vetId) {
    document.getElementById('docModalSchedule').innerHTML = '<p style="color: var(--text-muted); text-align: center;">Loading...</p>';
    openModal('doctorModal');
    
    fetch('/api/doctors/' + vetId + '/profile')
        .then(res => res.json())
        .then(res => {
            if (res.success) {
                // Populate Profile
                document.getElementById('docModalName').innerText = 'Dr. ' + res.profile.first_name + ' ' + res.profile.last_name;
                document.getElementById('docModalSpecialty').innerText = res.profile.specialization;
                document.getElementById('docModalPhone').innerText = res.profile.phone;
                document.getElementById('docModalGrad').innerText = res.profile.graduated_from || 'N/A';
                document.getElementById('docModalExp').innerText = res.profile.experience_years || '0';
                document.getElementById('docModalBio').innerText = res.profile.bio || 'No biography available.';
                
                // Populate Schedule
                const scheduleContainer = document.getElementById('docModalSchedule');
                if (res.schedule.length === 0) {
                    scheduleContainer.innerHTML = '<p style="color: var(--text-muted); text-align: center; margin-top: 2rem;">No upcoming appointments.</p>';
                    return;
                }
                
                scheduleContainer.innerHTML = '';
                res.schedule.forEach(apt => {
                    const card = document.createElement('div');
                    card.style.background = 'rgba(255,255,255,0.05)';
                    card.style.padding = '1rem';
                    card.style.borderRadius = 'var(--border-radius)';
                    card.style.borderLeft = '4px solid var(--warm-orange)';
                    
                    card.innerHTML = `
                        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 0.5rem;">
                            <div>
                                <strong style="display: block;">${apt.date} at ${apt.time}</strong>
                                <span style="color: var(--soft-teal); font-size: 0.9rem;">Pet: ${apt.pet_name} (${apt.species})</span>
                            </div>
                        </div>
                        <div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid var(--glass-border);">
                            <form onsubmit="updateDoctorVitals(event, ${apt.appointment_id})" style="display: flex; gap: 0.5rem;">
                                <input type="text" id="docVital_${apt.appointment_id}" class="form-control" placeholder="Update vital status or notes..." style="padding: 0.5rem; font-size: 0.9rem;" required>
                                <button type="submit" class="btn btn-secondary" style="padding: 0.5rem 1rem; font-size: 0.9rem; border-radius: var(--border-radius);">Save</button>
                            </form>
                        </div>
                    `;
                    scheduleContainer.appendChild(card);
                });
            } else {
                document.getElementById('docModalSchedule').innerHTML = '<p style="color: #e53935; text-align: center;">Error loading profile.</p>';
            }
        })
        .catch(err => {
            document.getElementById('docModalSchedule').innerHTML = '<p style="color: #e53935; text-align: center;">Network error.</p>';
        });
}

window.updateDoctorVitals = function(event, appointmentId) {
    event.preventDefault();
    const notesInput = document.getElementById('docVital_' + appointmentId);
    const notes = notesInput.value;
    
    fetch('/api/treatments', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            appointment_id: appointmentId,
            notes: notes
        })
    })
    .then(res => res.json())
    .then(res => {
        if (res.success) {
            showToast('Vitals updated for appointment!', 'success');
            notesInput.value = '';
        } else {
            showToast('Failed to update vitals: ' + res.message, 'error');
        }
    })
    .catch(err => showToast('Network Error', 'error'));
}
