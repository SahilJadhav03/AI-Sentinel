// ==========================
// Dashboard Interactions
// ==========================

function initDashboardInteractions() {
    // Filter chips functionality
    const filterChips = document.querySelectorAll('.filter-chips .md-chip');

    filterChips.forEach(chip => {
        chip.addEventListener('click', function () {
            const filterValue = this.getAttribute('data-filter') || this.textContent.trim().toLowerCase();

            // If clicking "All", deselect others
            if (filterValue === 'all') {
                filterChips.forEach(c => c.classList.remove('md-chip-selected'));
                this.classList.add('md-chip-selected');
            } else {
                // Remove "All" selection
                filterChips.forEach(c => {
                    const cFilter = c.getAttribute('data-filter') || c.textContent.trim().toLowerCase();
                    if (cFilter === 'all') {
                        c.classList.remove('md-chip-selected');
                    }
                });

                // Toggle this chip
                this.classList.toggle('md-chip-selected');
            }

            // Update aria
            this.setAttribute('aria-pressed', this.classList.contains('md-chip-selected'));

            // Filter table rows
            filterIncidents();
        });
    });

    function filterIncidents() {
        const selectedFilters = Array.from(filterChips)
            .filter(chip => chip.classList.contains('md-chip-selected'))
            .map(chip => chip.getAttribute('data-filter') || chip.textContent.trim().toLowerCase());

        const rows = document.querySelectorAll('.table-row');

        rows.forEach(row => {
            const severity = row.getAttribute('data-severity');

            if (selectedFilters.includes('all') || selectedFilters.includes(severity)) {
                row.style.display = 'grid';
            } else {
                row.style.display = 'none';
            }
        });
    }
}

// Snackbar functionality
function showSnackbar(message) {
    const snackbar = document.getElementById('snackbar');
    if (!snackbar) return;

    const textEl = snackbar.querySelector('.snackbar-text');
    if (textEl) textEl.textContent = message;

    snackbar.classList.add('visible');

    setTimeout(() => {
        snackbar.classList.remove('visible');
    }, 4000);
}

// Initialize on first load
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initDashboardInteractions);
} else {
    initDashboardInteractions();
}

// Export for reinitialization after router navigation
window.initDashboardInteractions = initDashboardInteractions;
window.showSnackbar = showSnackbar;
