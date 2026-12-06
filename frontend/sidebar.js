
document.addEventListener("DOMContentLoaded", function () {
    // Prevent duplicate sidebar creation
    if (document.getElementById("appSidebar")) {
        return;
    }

    // Detect whether the current page is inside the pages folder
    const isFeaturePage = window.location.pathname.includes("/pages/");

    // Correct navigation paths for dashboard and feature pages
    const links = isFeaturePage
        ? {
            dashboard: "../index.html",
            vehicles: "vehicles.html",
            gate: "gate.html",
            vision: "vision.html",
            shipments: "shipments.html",
            yard: "yard.html"
        }
        : {
            dashboard: "index.html",
            vehicles: "pages/vehicles.html",
            gate: "pages/gate.html",
            vision: "pages/vision.html",
            shipments: "pages/shipments.html",
            yard: "pages/yard.html"
        };

    // Identify the current page
    const fileName = window.location.pathname.split("/").pop().toLowerCase();

    const currentPage = {
        "index.html": "dashboard",
        "vehicles.html": "vehicles",
        "gate.html": "gate",
        "vision.html": "vision",
        "shipments.html": "shipments",
        "yard.html": "yard"
    }[fileName] || "dashboard";

    // Sidebar HTML
    const sidebarHTML = `
        <aside class="app-sidebar" id="appSidebar">

            <div class="sidebar-brand">
                <div class="sidebar-logo">SG</div>
                <div>
                    <h2>SmartGate</h2>
                    <p>Yard Management</p>
                </div>
            </div>

            <div class="sidebar-section-title">MAIN MENU</div>

            <nav class="sidebar-nav">

                <a href="${links.dashboard}"
                   class="sidebar-link"
                   data-page="dashboard">
                    <span class="sidebar-icon">⌂</span>
                    <span>Dashboard</span>
                </a>

                <a href="${links.vehicles}"
                   class="sidebar-link"
                   data-page="vehicles">
                    <span class="sidebar-icon">🚛</span>
                    <span>Vehicles</span>
                </a>

                <a href="${links.gate}"
                   class="sidebar-link"
                   data-page="gate">
                    <span class="sidebar-icon">🚧</span>
                    <span>Gate Management</span>
                </a>

                <a href="${links.vision}"
                   class="sidebar-link"
                   data-page="vision">
                    <span class="sidebar-icon">📷</span>
                    <span>Vision & OCR</span>
                </a>

                <a href="${links.shipments}"
                   class="sidebar-link"
                   data-page="shipments">
                    <span class="sidebar-icon">📦</span>
                    <span>Shipments</span>
                </a>

                <a href="${links.yard}"
                   class="sidebar-link"
                   data-page="yard">
                    <span class="sidebar-icon">🏭</span>
                    <span>Yard Management</span>
                </a>

            </nav>

            <div class="sidebar-bottom">
                <div class="sidebar-status">
                    <span class="status-dot"></span>
                    System Online
                </div>
                <p>SmartGate v1.0.0</p>
            </div>

        </aside>

        <button
            type="button"
            class="sidebar-menu-toggle"
            id="sidebarMenuToggle"
            aria-label="Toggle navigation"
            aria-expanded="false">
            ☰
        </button>
    `;

    // Insert sidebar into the page
    document.body.insertAdjacentHTML("afterbegin", sidebarHTML);

    // Highlight active page
    document.querySelectorAll(".sidebar-link").forEach(function (link) {
        if (link.dataset.page === currentPage) {
            link.classList.add("active");
        }
    });

    // Move page content into a wrapper so it sits beside the sidebar
    const pageContent = document.createElement("div");
    pageContent.className = "app-page-content";

    const scripts = Array.from(document.body.children).filter(function (element) {
        return element.tagName === "SCRIPT";
    });

    Array.from(document.body.children).forEach(function (element) {
        if (
            element.id !== "appSidebar" &&
            element.id !== "sidebarMenuToggle" &&
            element.tagName !== "SCRIPT"
        ) {
            pageContent.appendChild(element);
        }
    });

    document.body.insertBefore(pageContent, scripts[0] || null);

    // Mobile sidebar toggle
    const menuButton = document.getElementById("sidebarMenuToggle");
    const sidebar = document.getElementById("appSidebar");

    menuButton.addEventListener("click", function () {
        const isOpen = sidebar.classList.toggle("open");
        menuButton.setAttribute("aria-expanded", String(isOpen));
        menuButton.textContent = isOpen ? "✕" : "☰";
    });

    // Close mobile sidebar after selecting a navigation link
    document.querySelectorAll(".sidebar-link").forEach(function (link) {
        link.addEventListener("click", function () {
            sidebar.classList.remove("open");
            menuButton.setAttribute("aria-expanded", "false");
            menuButton.textContent = "☰";
        });
    });

    // Close sidebar when clicking outside it on mobile
    document.addEventListener("click", function (event) {
        if (
            window.innerWidth <= 900 &&
            sidebar.classList.contains("open") &&
            !sidebar.contains(event.target) &&
            !menuButton.contains(event.target)
        ) {
            sidebar.classList.remove("open");
            menuButton.setAttribute("aria-expanded", "false");
            menuButton.textContent = "☰";
        }
    });
});
