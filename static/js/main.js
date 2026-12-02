document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("sidebar");
    const toggleBtn = document.getElementById("toggleSidebar");

    if (sidebar && localStorage.getItem("sidebarCollapsed") === "true") {
        sidebar.classList.add("collapsed");
    }

    requestAnimationFrame(() => {
        requestAnimationFrame(() => {
            document.documentElement.classList.remove("no-transition");
        });
    });

    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", () => {
            if (window.innerWidth < 992) {
                sidebar.classList.toggle("mobile-open");
            } else {
                const isCollapsed = !sidebar.classList.contains("collapsed");
                sidebar.classList.toggle("collapsed", isCollapsed);
                document.documentElement.classList.toggle("sidebar-collapsed", isCollapsed);
                localStorage.setItem("sidebarCollapsed", isCollapsed);
            }
        });
    }

    // Active menu highlight based on current URL path (longest prefix match)
    const currentPath = window.location.pathname;
    const menuLinks = document.querySelectorAll(".sidebar-menu .menu-item");
    let bestMatch = null;

    menuLinks.forEach((link) => {
        const href = link.getAttribute("href");
        if (!href || href === "#") return;
        if (currentPath === href) {
            bestMatch = link;
        } else if (href !== "/dashboard" && currentPath.startsWith(href)) {
            if (!bestMatch || href.length > bestMatch.getAttribute("href").length) {
                bestMatch = link;
            }
        }
    });
    if (bestMatch) {
        bestMatch.classList.add("active");
    }

    // Enhance standard .page-header on module pages with quick pill navigation
    const pageHeader = document.querySelector(".page-header");
    if (pageHeader && !pageHeader.dataset.enhanced && !pageHeader.querySelector(".topbar-pills")) {
        pageHeader.dataset.enhanced = "true";
        const existingChildren = Array.from(pageHeader.children);
        const infoWrapper = document.createElement("div");
        infoWrapper.className = "page-header-info";
        existingChildren.forEach((child) => infoWrapper.appendChild(child));

        const actionWrapper = document.createElement("div");
        actionWrapper.className = "topbar-pills";
        actionWrapper.innerHTML = `
            <a href="/dashboard" class="pill-btn-glass">&larr; Dashboard</a>
            <a href="/tryout/leaderboard" class="pill-btn-solid">Leaderboard</a>
        `;

        pageHeader.appendChild(infoWrapper);
        pageHeader.appendChild(actionWrapper);
    }

    // Smooth AJAX Live-Filter for GET filter forms inside .card
    const getForms = document.querySelectorAll('.card form[method="GET"]');
    getForms.forEach((form) => {
        const card = form.closest(".card");
        if (!card) return;

        let activeController = null;
        let debounceTimer = null;

        function getTargetContainer(root) {
            return root.querySelector(".table-responsive") || root.querySelector("#challengeGrid");
        }

        async function executeSmoothFilter(customUrl = null) {
            const target = getTargetContainer(card);
            if (!target) return;

            if (activeController) activeController.abort();
            activeController = new AbortController();

            const url = customUrl ? new URL(customUrl, window.location.origin) : new URL(form.action);
            if (!customUrl) {
                const formData = new FormData(form);
                url.search = new URLSearchParams(formData).toString();
            }

            target.classList.add("is-filtering");

            try {
                const response = await fetch(url.toString(), { signal: activeController.signal });
                if (!response.ok) throw new Error("Network response error");

                const htmlText = await response.text();
                const doc = new DOMParser().parseFromString(htmlText, "text/html");

                const matchedForm = Array.from(doc.querySelectorAll('.card form[method="GET"]'))
                    .find((f) => f.getAttribute("action") === form.getAttribute("action"));
                const newCard = matchedForm ? matchedForm.closest(".card") : null;
                const newTarget = newCard ? getTargetContainer(newCard) : null;

                if (newTarget) {
                    setTimeout(() => {
                        target.innerHTML = newTarget.innerHTML;

                        const oldHeader = card.firstElementChild;
                        const newHeader = newCard.firstElementChild;
                        if (oldHeader && newHeader && oldHeader !== form && newHeader !== matchedForm) {
                            oldHeader.innerHTML = newHeader.innerHTML;
                        }

                        const oldKatSelect = form.querySelector('select[name="kategori"]');
                        const newKatSelect = matchedForm.querySelector('select[name="kategori"]');
                        if (oldKatSelect && newKatSelect) {
                            oldKatSelect.value = newKatSelect.value;
                        }

                        const oldReset = form.querySelector("a.btn-secondary");
                        const newReset = matchedForm.querySelector("a.btn-secondary");
                        if (newReset && !oldReset) {
                            form.appendChild(newReset.cloneNode(true));
                        } else if (!newReset && oldReset) {
                            oldReset.remove();
                        }

                        window.history.replaceState({}, "", url.toString());

                        requestAnimationFrame(() => {
                            target.classList.remove("is-filtering");
                        });
                    }, 140);
                } else {
                    window.location.href = url.toString();
                }
            } catch (err) {
                if (err.name !== "AbortError") {
                    window.location.href = url.toString();
                }
            }
        }

        form.submit = function () {
            executeSmoothFilter();
        };

        form.addEventListener("submit", function (e) {
            e.preventDefault();
            executeSmoothFilter();
        });

        const searchInput = form.querySelector('input[name="q"]');
        if (searchInput) {
            searchInput.addEventListener("input", function () {
                clearTimeout(debounceTimer);
                debounceTimer = setTimeout(() => {
                    executeSmoothFilter();
                }, 350);
            });
        }

        card.addEventListener("click", function (e) {
            const resetLink = e.target.closest('form[method="GET"] a.btn-secondary');
            if (resetLink) {
                e.preventDefault();
                form.querySelectorAll("input[type='text']").forEach((inp) => (inp.value = ""));
                form.querySelectorAll("select").forEach((sel) => (sel.selectedIndex = 0));
                executeSmoothFilter(resetLink.href);
                return;
            }

            const tabLink = e.target.closest('a[href*="kategori="]');
            if (tabLink && !tabLink.closest("form")) {
                e.preventDefault();
                executeSmoothFilter(tabLink.href);
            }
        });
    });
});
