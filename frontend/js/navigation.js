// ==========================
// Navigation Drawer
// ==========================

(function () {
    const navDrawer = document.getElementById('navDrawer');
    const menuButton = document.getElementById('menuButton');
    const appContainer = document.querySelector('.app-container');
    const navItems = document.querySelectorAll('.nav-item');

    // Menu toggle
    if (menuButton && navDrawer) {
        menuButton.addEventListener('click', () => {
            const isOpen = !navDrawer.classList.contains('closed');
            navDrawer.classList.toggle('closed');
            navDrawer.classList.toggle('open', !isOpen);
            appContainer?.classList.toggle('nav-closed', isOpen);

            // Update aria
            menuButton.setAttribute('aria-expanded', !isOpen);
        });
    }

    // Navigation item selection
    navItems.forEach(item => {
        item.addEventListener('click', function (e) {
            e.preventDefault();

            // Get the target page from href
            const targetPage = this.getAttribute('href');

            // Navigate using router
            if (window.router && targetPage) {
                window.router.navigate(targetPage);
            }

            // On mobile, close drawer after selection
            if (window.innerWidth < 1024) {
                navDrawer.classList.add('closed');
                navDrawer.classList.remove('open');
                appContainer?.classList.add('nav-closed');
            }
        });
    });

    // Handle resize
    let resizeTimer;
    window.addEventListener('resize', () => {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(() => {
            if (window.innerWidth >= 1024) {
                navDrawer.classList.remove('closed', 'open');
                appContainer?.classList.remove('nav-closed');
            } else {
                navDrawer.classList.add('closed');
                appContainer?.classList.add('nav-closed');
            }
        }, 250);
    });

    // Initialize based on screen size
    if (window.innerWidth < 1024) {
        navDrawer.classList.add('closed');
        appContainer?.classList.add('nav-closed');
    }
})();
