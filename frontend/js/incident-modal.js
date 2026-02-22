// ==========================
// Incident Detail Modal
// ==========================

function showIncidentDetail(incidentId) {
    const incident = window.getIncidentById(incidentId);
    if (!incident) {
        console.error('Incident not found:', incidentId);
        return;
    }

    // Create modal overlay
    const modalOverlay = document.createElement('div');
    modalOverlay.className = 'modal-overlay';
    modalOverlay.id = 'incidentModal';

    // Create modal content
    modalOverlay.innerHTML = `
    <div class="md-dialog incident-detail-modal">
      <div class="dialog-header">
        <div>
          <h2 class="headline-small">Incident #${incident.id}</h2>
          <p class="body-medium text-secondary">${incident.type} - ${incident.time}</p>
        </div>
        <button class="md-icon-button" onclick="closeIncidentModal()" aria-label="Close">
          <span class="material-symbols-outlined">close</span>
        </button>
      </div>
      
      <div class="dialog-content">
        <!-- Severity Badge -->
        <div class="incident-severity">
          <span class="risk-badge risk-badge-${incident.severity}">${incident.severity.toUpperCase()}</span>
          <div class="risk-score-compact">
            <span class="title-large">${incident.riskScore}</span>
            <span class="body-small text-secondary">/10</span>
          </div>
        </div>
        
        <!-- Timeline -->
        <div class="incident-timeline">
          <div class="timeline-item">
            <div class="timeline-icon">
              <span class="material-symbols-outlined">person</span>
            </div>
            <div class="timeline-content">
              <h3 class="title-small">User Prompt</h3>
              <div class="code-block">
                <code>${escapeHtml(incident.prompt)}</code>
              </div>
              <div class="timeline-meta">
                <span class="body-small text-secondary">Model: <code>${incident.model}</code></span>
                <span class="body-small text-secondary">User: ${incident.user}</span>
              </div>
            </div>
          </div>
          
          <div class="timeline-item">
            <div class="timeline-icon timeline-icon-warning">
              <span class="material-symbols-outlined">shield</span>
            </div>
            <div class="timeline-content">
              <h3 class="title-small">Security Scan</h3>
              <div class="violations-list">
                ${incident.ruleViolations.map(rule => `
                  <div class="violation-item">
                    <span class="material-symbols-outlined text-error">cancel</span>
                    <span class="body-medium">${rule}</span>
                  </div>
                `).join('')}
              </div>
              <div class="timeline-meta">
                <span class="body-small text-secondary">${incident.ruleViolations.length} rule(s) violated</span>
              </div>
            </div>
          </div>
          
          <div class="timeline-item">
            <div class="timeline-icon timeline-icon-${incident.response.includes('BLOCKED') ? 'success' : 'primary'}">
              <span class="material-symbols-outlined">${incident.response.includes('BLOCKED') ? 'block' : 'smart_toy'}</span>
            </div>
            <div class="timeline-content">
              <h3 class="title-small">Response</h3>
              <div class="code-block ${incident.response.includes('BLOCKED') ? 'blocked' : ''}">
                <code>${escapeHtml(incident.response)}</code>
              </div>
              ${incident.response.includes('BLOCKED') ?
            '<span class="risk-badge risk-badge-low">Request Blocked</span>' :
            '<span class="risk-badge risk-badge-medium">Flagged for Review</span>'}
            </div>
          </div>
        </div>
        
        <!-- Evidence Section -->
        <div class="evidence-section">
          <h3 class="title-medium">Evidence Bundle</h3>
          <p class="body-small text-secondary">All relevant data for forensic analysis</p>
          <div class="evidence-items">
            <div class="evidence-item">
              <span class="material-symbols-outlined">description</span>
              <span class="body-medium">Full request/response log</span>
            </div>
            <div class="evidence-item">
              <span class="material-symbols-outlined">fingerprint</span>
              <span class="body-medium">Session metadata & hashes</span>
            </div>
            <div class="evidence-item">
              <span class="material-symbols-outlined">rule</span>
              <span class="body-medium">Policy evaluation results</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="dialog-actions">
        <button class="md-text-button" onclick="closeIncidentModal()">
          <span>Close</span>
        </button>
        <button class="md-outlined-button" onclick="exportIncident('${incident.id}')">
          <span class="material-symbols-outlined">file_download</span>
          <span>Export Evidence</span>
        </button>
        <button class="md-filled-button" onclick="quarantineIncident('${incident.id}'); closeIncidentModal()">
          <span class="material-symbols-outlined">block</span>
          <span>Quarantine Source</span>
        </button>
      </div>
    </div>
  `;

    // Add to body
    document.body.appendChild(modalOverlay);

    // Trigger animation
    requestAnimationFrame(() => {
        modalOverlay.classList.add('visible');
        const dialog = modalOverlay.querySelector('.md-dialog');
        dialog.classList.add('open');
    });

    // Close on overlay click
    modalOverlay.addEventListener('click', (e) => {
        if (e.target === modalOverlay) {
            closeIncidentModal();
        }
    });

    // Close on Escape key
    const escapeHandler = (e) => {
        if (e.key === 'Escape') {
            closeIncidentModal();
            document.removeEventListener('keydown', escapeHandler);
        }
    };
    document.addEventListener('keydown', escapeHandler);
}

function closeIncidentModal() {
    const modal = document.getElementById('incidentModal');
    if (modal) {
        const dialog = modal.querySelector('.md-dialog');
        dialog.classList.remove('open');
        modal.classList.remove('visible');

        setTimeout(() => {
            modal.remove();
        }, 300);
    }
}

function quarantineIncident(incidentId) {
    window.showSnackbar(`Incident ${incidentId} source quarantined`);
    console.log('Quarantine incident:', incidentId);
}

function exportIncident(incidentId) {
    const incident = window.getIncidentById(incidentId);
    window.showSnackbar(`Exporting evidence for ${incidentId}...`);
    console.log('Export incident:', incident);

    // Simulate download
    setTimeout(() => {
        window.showSnackbar(`Export created: incident_${incidentId}_evidence.zip (3.2 MB)`);
    }, 1500);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Make functions globally available
window.showIncidentDetail = showIncidentDetail;
window.closeIncidentModal = closeIncidentModal;
window.quarantineIncident = quarantineIncident;
window.exportIncident = exportIncident;
