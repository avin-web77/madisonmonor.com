/**
 * GamblingORB Theme – main.js
 *
 * Vanilla JS for all interactive UI components.
 * Wrapped in DOMContentLoaded so it is safe to load in <head> or footer.
 */

(function () {
   "use strict";

   document.addEventListener("DOMContentLoaded", function () {
      // ────────────────────────────────────────────────────────────
      // 1. Hamburger menu toggle
      // ────────────────────────────────────────────────────────────
      var mobMenu = document.querySelector(".mob-menu");
      var hamburgers = document.querySelectorAll(".js-hamburger");

      function openMobMenu() {
         mobMenu.classList.add("is-open");
         mobMenu.setAttribute("aria-hidden", "false");
         document.body.style.overflow = "hidden";
      }

      function closeMobMenu() {
         mobMenu.classList.remove("is-open");
         mobMenu.setAttribute("aria-hidden", "true");
         document.body.style.overflow = "";
      }

      if (mobMenu && hamburgers.length) {
         hamburgers.forEach(function (btn) {
            btn.addEventListener("click", function () {
               if (mobMenu.classList.contains("is-open")) {
                  closeMobMenu();
               } else {
                  openMobMenu();
               }
            });
         });

         document.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && mobMenu.classList.contains("is-open")) {
               closeMobMenu();
            }
         });
      }

      // ────────────────────────────────────────────────────────────
      // 1b. Mobile submenu panels
      // ────────────────────────────────────────────────────────────
      if (mobMenu) {
         var childItems = mobMenu.querySelectorAll(
            ".mob-menu__list > li.menu-item-has-children"
         );

         childItems.forEach(function (li) {
            var link = li.querySelector(":scope > a");
            var subUl = li.querySelector(":scope > ul");
            if (!link || !subUl) return;

            var parentText = link.textContent.trim();

            // Wrap link + arrow in a row div
            var row = document.createElement("div");
            row.className = "mob-item-row";
            li.insertBefore(row, link);
            row.appendChild(link);

            var arrowBtn = document.createElement("button");
            arrowBtn.className = "mob-arrow-btn";
            arrowBtn.setAttribute("aria-label", "Almenu megnyitása");
            arrowBtn.textContent = "›";
            row.appendChild(arrowBtn);

            // Build submenu panel
            var panel = document.createElement("div");
            panel.className = "mob-submenu-panel";

            var panelTop = document.createElement("div");
            panelTop.className = "mob-submenu-panel__top";

            var backBtn = document.createElement("button");
            backBtn.className = "mob-submenu-back";
            backBtn.textContent = parentText;

            var closeBtn = document.createElement("button");
            closeBtn.className = "mob-menu__close";
            closeBtn.setAttribute("aria-label", "Bezárás");
            closeBtn.textContent = "✕";

            panelTop.appendChild(backBtn);
            panelTop.appendChild(closeBtn);
            panel.appendChild(panelTop);

            // Move submenu items into a new list
            var panelList = document.createElement("ul");
            panelList.className = "mob-submenu-panel__list";
            subUl.querySelectorAll("li").forEach(function (item) {
               panelList.appendChild(item.cloneNode(true));
            });
            panel.appendChild(panelList);
            subUl.remove();

            mobMenu.appendChild(panel);

            // Arrow → open panel
            arrowBtn.addEventListener("click", function (e) {
               e.stopPropagation();
               panel.classList.add("is-open");
            });

            // Back → close panel only
            backBtn.addEventListener("click", function () {
               panel.classList.remove("is-open");
            });

            // X → close panel + whole menu
            closeBtn.addEventListener("click", function () {
               panel.classList.remove("is-open");
               closeMobMenu();
            });
         });
      }

      // ────────────────────────────────────────────────────────────
      // 2. Submenu toggle (.js-toggle-submenu → nearest .bfad71d)
      // ────────────────────────────────────────────────────────────
      var submenuToggles = document.querySelectorAll(".js-toggle-submenu");

      submenuToggles.forEach(function (toggle) {
         toggle.addEventListener("click", function (e) {
            var parentLi = toggle.closest("li");
            if (!parentLi) return;

            var submenu = parentLi.querySelector(".bfad71d");
            if (!submenu) return;

            var isOpen = parentLi.classList.toggle("submenu-open");
            submenu.setAttribute("aria-hidden", isOpen ? "false" : "true");
            toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");

            // On desktop, prevent navigating when toggling the dropdown
            if (window.innerWidth >= 992) {
               e.preventDefault();
            }

            // Close other open submenus at the same level
            var siblings = parentLi.parentElement
               ? parentLi.parentElement.querySelectorAll(".submenu-open")
               : [];
            siblings.forEach(function (sib) {
               if (sib !== parentLi) {
                  sib.classList.remove("submenu-open");
                  var sibSubmenu = sib.querySelector(".bfad71d");
                  var sibToggle = sib.querySelector(".js-toggle-submenu");
                  if (sibSubmenu)
                     sibSubmenu.setAttribute("aria-hidden", "true");
                  if (sibToggle)
                     sibToggle.setAttribute("aria-expanded", "false");
               }
            });
         });
      });

      // Close all submenus when clicking outside the nav
      document.addEventListener("click", function (e) {
         if (
            !e.target.closest(".bfad-main-nav") &&
            !e.target.closest(".js-toggle-submenu")
         ) {
            document.querySelectorAll(".submenu-open").forEach(function (el) {
               el.classList.remove("submenu-open");
               var sub = el.querySelector(".bfad71d");
               var lnk = el.querySelector(".js-toggle-submenu");
               if (sub) sub.setAttribute("aria-hidden", "true");
               if (lnk) lnk.setAttribute("aria-expanded", "false");
            });
         }
      });

      // ────────────────────────────────────────────────────────────
      // 3. Language menu toggle (.js-lang-toggle → .bfadf65)
      // ────────────────────────────────────────────────────────────
      var langToggle = document.querySelector(".js-lang-toggle");
      var langList = document.querySelector(".bfadf65");

      if (langToggle && langList) {
         langToggle.addEventListener("click", function (e) {
            e.stopPropagation();
            var isOpen = langToggle.classList.toggle("lang-open");
            langList.style.display = isOpen ? "block" : "none";
            langToggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
         });

         document.addEventListener("click", function (e) {
            if (!e.target.closest(".bfad283")) {
               langToggle.classList.remove("lang-open");
               langList.style.display = "none";
               langToggle.setAttribute("aria-expanded", "false");
            }
         });
      }

      // ────────────────────────────────────────────────────────────
      // 4. Cookie notice – slide-up dismiss on .js-cookie-accept
      // ────────────────────────────────────────────────────────────
      var cookieBar = document.querySelector(".js-cookie");
      var cookieAccept = document.querySelector(".js-cookie-accept");

      if (cookieBar && cookieAccept) {
         // Show only if not previously accepted
         var cookieKey = "orbCookieAccepted";
         if (localStorage.getItem(cookieKey)) {
            cookieBar.style.display = "none";
         } else {
            cookieBar.style.display = "";
         }

         function dismissCookieBar() {
            cookieBar.style.transition =
               "opacity 0.3s ease, transform 0.3s ease";
            cookieBar.style.opacity = "0";
            cookieBar.style.transform = "translateY(100%)";
            setTimeout(function () {
               cookieBar.style.display = "none";
            }, 350);
            localStorage.setItem(cookieKey, "1");
         }

         cookieAccept.addEventListener("click", dismissCookieBar);
         cookieAccept.addEventListener("keydown", function (e) {
            if (e.key === "Enter" || e.key === " ") {
               e.preventDefault();
               dismissCookieBar();
            }
         });
      }

      // ────────────────────────────────────────────────────────────
      // 5. Scroll-to-top button (.js-scroll)
      // ────────────────────────────────────────────────────────────
      var scrollBtn = document.querySelector(".js-scroll");

      if (scrollBtn) {
         // Show button only after scrolling 300 px
         function onScroll() {
            if (window.scrollY > 300) {
               scrollBtn.classList.add("is-visible");
            } else {
               scrollBtn.classList.remove("is-visible");
            }
         }

         window.addEventListener("scroll", onScroll, { passive: true });
         onScroll(); // run once on load

         scrollBtn.addEventListener("click", function () {
            window.scrollTo({ top: 0, behavior: "smooth" });
         });
      }

      // ────────────────────────────────────────────────────────────
      // 6. TOC (Table of Contents) toggle
      //    .js-toc_table_title → toggles .active and shows/hides
      //    the next sibling .js-toc_table_list_heading
      // ────────────────────────────────────────────────────────────
      var tocTitles = document.querySelectorAll(".js-toc_table_title");

      tocTitles.forEach(function (title) {
         // Find the matching list element (next sibling with the class)
         function findTocList(el) {
            var next = el.nextElementSibling;
            while (next) {
               if (next.classList.contains("js-toc_table_list_heading")) {
                  return next;
               }
               next = next.nextElementSibling;
            }
            return null;
         }

         var tocList = findTocList(title);

         // Default: collapsed
         if (tocList) {
            tocList.style.display = "none";
         }

         title.addEventListener("click", function () {
            var isActive = title.classList.toggle("active");
            if (tocList) {
               tocList.style.display = isActive ? "block" : "none";
            }
         });
      });

      // ────────────────────────────────────────────────────────────
      // 7. Screenshots slider (drag / wheel / touch)
      // ────────────────────────────────────────────────────────────
      var slider = document.querySelector(".screenshots-grid.is-slider");

      if (slider) {
         var isDown = false, startX, scrollLeft;

         slider.addEventListener("mousedown", function (e) {
            isDown = true;
            slider.classList.add("is-dragging");
            startX = e.pageX;
            scrollLeft = slider.scrollLeft;
            e.preventDefault();
         });

         document.addEventListener("mouseup", function () {
            isDown = false;
            slider.classList.remove("is-dragging");
         });

         document.addEventListener("mousemove", function (e) {
            if (!isDown) return;
            slider.scrollLeft = scrollLeft - (e.pageX - startX) * 1.5;
         });

         slider.addEventListener("wheel", function (e) {
            e.preventDefault();
            slider.scrollLeft += e.deltaY + e.deltaX * 2;
         }, { passive: false });

         var touchX, touchScroll;
         slider.addEventListener("touchstart", function (e) {
            touchX = e.touches[0].pageX;
            touchScroll = slider.scrollLeft;
         }, { passive: true });

         slider.addEventListener("touchmove", function (e) {
            slider.scrollLeft = touchScroll + (touchX - e.touches[0].pageX);
         }, { passive: true });
      }

      // ────────────────────────────────────────────────────────────
      // 8. Smooth anchor links (optional UX enhancement)
      // ────────────────────────────────────────────────────────────
      document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
         anchor.addEventListener("click", function (e) {
            var target = document.querySelector(anchor.getAttribute("href"));
            if (target) {
               e.preventDefault();
               target.scrollIntoView({ behavior: "smooth", block: "start" });
            }
         });
      });
   }); // end DOMContentLoaded
})();
