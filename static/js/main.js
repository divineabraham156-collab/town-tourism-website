document.addEventListener('DOMContentLoaded', () => {
    const menuButtons = document.querySelectorAll('.sidebar-menu-btn, .mobile-menu-btn');
    const sidebar = document.querySelector('.sidebar');
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const isFinePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

    // Reset exit state on load/restore
    document.body.classList.remove('page-exit');
    if (!prefersReducedMotion) {
        requestAnimationFrame(() => document.body.classList.add('page-enter'));
    }

    window.addEventListener('pageshow', () => {
        document.body.classList.remove('page-exit');
        if (!prefersReducedMotion) {
            document.body.classList.add('page-enter');
        }
    });

    // Scroll reveal animations
    if (!prefersReducedMotion) {
        const revealTargets = document.querySelectorAll('.hero, .section-inner, .hero-panel, .quote-card, .history-card, .event-card, .news-card, .explore-card, .gallery-item, .feature-card, .contact-info-item, .contact-form, .hero-stat');
        const revealObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('reveal-visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });

        revealTargets.forEach((target, index) => {
            target.classList.add('reveal-on-scroll');
            target.style.transitionDelay = `${Math.min(index * 60, 240)}ms`;
            revealObserver.observe(target);
        });

        // Custom cursor for mouse users only
        if (isFinePointer && window.innerWidth > 1024) {
            const cursor = document.createElement('div');
            cursor.className = 'custom-cursor';
            document.body.appendChild(cursor);

            document.addEventListener('mousemove', (event) => {
                cursor.style.left = `${event.clientX}px`;
                cursor.style.top = `${event.clientY}px`;
            });
            document.addEventListener('mousedown', () => cursor.classList.add('cursor-click'));
            document.addEventListener('mouseup', () => cursor.classList.remove('cursor-click'));
            document.addEventListener('mouseleave', () => { cursor.style.opacity = '0'; });
            document.addEventListener('mouseenter', () => { cursor.style.opacity = '0.85'; });

            document.querySelectorAll('a, button, .hero-cta, .hero-ghost, .section-cta, .event-lightbox-trigger, .gallery-item').forEach((el) => {
                el.addEventListener('mouseenter', () => cursor.classList.add('cursor-hover'));
                el.addEventListener('mouseleave', () => cursor.classList.remove('cursor-hover'));
            });
        }
    }

    function setAriaExpanded(val) {
        menuButtons.forEach((b) => {
            b.setAttribute('aria-expanded', String(val));
            if (b.classList.contains('mobile-menu-btn')) {
                b.setAttribute('aria-label', val ? 'Close menu' : 'Open menu');
            }
        });
    }

    let focusTrapHandler = null;

    function enableFocusTrap(container) {
        const focusable = container.querySelectorAll('a[href], button, input, textarea, select, [tabindex]:not([tabindex="-1"])');
        if (!focusable.length) return;
        const first = focusable[0];
        const last = focusable[focusable.length - 1];
        first.focus();

        focusTrapHandler = (e) => {
            if (e.key === 'Tab') {
                if (e.shiftKey) {
                    if (document.activeElement === first) {
                        e.preventDefault();
                        last.focus();
                    }
                } else {
                    if (document.activeElement === last) {
                        e.preventDefault();
                        first.focus();
                    }
                }
            }
            if (e.key === 'Escape') {
                closeSidebar();
            }
        };
        document.addEventListener('keydown', focusTrapHandler);
    }

    function disableFocusTrap() {
        if (focusTrapHandler) document.removeEventListener('keydown', focusTrapHandler);
        focusTrapHandler = null;
    }

    function openSidebar() {
        if (!sidebar) return;
        sidebar.classList.add('open');
        setAriaExpanded(true);
        sidebar.setAttribute('aria-hidden', 'false');
        enableFocusTrap(sidebar);
    }

    function closeSidebar() {
        if (!sidebar) return;
        sidebar.classList.remove('open');
        setAriaExpanded(false);
        if (window.innerWidth <= 1024) {
            sidebar.setAttribute('aria-hidden', 'true');
        } else {
            sidebar.setAttribute('aria-hidden', 'false');
        }
        disableFocusTrap();
    }

    if (menuButtons.length && sidebar) {
        menuButtons.forEach((button) => {
            button.addEventListener('click', (e) => {
                e.stopPropagation();
                if (sidebar.classList.contains('open')) closeSidebar(); else openSidebar();
            });
        });
    }

    // Close when clicking outside on small screens (matches CSS 1024px)
    document.addEventListener('click', (e) => {
        if (!sidebar) return;
        const target = e.target;
        if (!sidebar.contains(target) && !Array.from(menuButtons).some(b => b.contains(target))) {
            if (sidebar.classList.contains('open') && window.innerWidth <= 1024) {
                closeSidebar();
            }
        }
    });

    document.querySelectorAll('.sidebar-nav a').forEach((navLink) => {
        navLink.addEventListener('click', () => {
            if (sidebar && sidebar.classList.contains('open') && window.innerWidth <= 1024) {
                closeSidebar();
            }
        });
    });

    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
        anchor.addEventListener('click', (event) => {
            const href = anchor.getAttribute('href');
            if (href && href.length > 1) {
                const target = document.querySelector(href);
                if (target) {
                    event.preventDefault();
                    target.scrollIntoView({ behavior: 'smooth' });
                }
            }
        });
    });

    // Safe page transitions (without hijacking downloads, feeds, or modifier keys)
    if (!prefersReducedMotion) {
        document.querySelectorAll('a[href]').forEach((link) => {
            const href = link.getAttribute('href');
            if (!href) return;
            if (href.startsWith('#') || href.startsWith('mailto:') || href.startsWith('tel:') || href.startsWith('javascript:')) return;
            if (link.hasAttribute('download') || link.target === '_blank') return;
            if (href.endsWith('.ics') || href.endsWith('.pdf') || href.endsWith('.xml') || href.includes('/rss/')) return;
            if (href.startsWith('http') && !href.startsWith(location.origin)) return;

            link.addEventListener('click', (event) => {
                if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0 || event.defaultPrevented) {
                    return;
                }
                event.preventDefault();
                document.body.classList.add('page-exit');
                setTimeout(() => {
                    window.location.href = href;
                }, 180);
            });
        });
    }

    // Lineage search/filter
    const lineageSearch = document.getElementById('lineage-search');
    if (lineageSearch) {
        lineageSearch.addEventListener('input', (e) => {
            const q = e.target.value.trim().toLowerCase();
            document.querySelectorAll('#lineage-list article').forEach(item => {
                const name = item.getAttribute('data-name') || '';
                item.style.display = name.includes(q) ? '' : 'none';
            });
        });
    }

    // Shared image lightbox
    const lightbox = document.getElementById('lightbox');
    if (lightbox) {
        const lbImage = lightbox.querySelector('.lightbox-image');
        const lbCaption = lightbox.querySelector('.lightbox-caption');
        const closeBtn = lightbox.querySelector('.lightbox-close');
        const prevBtn = lightbox.querySelector('.lightbox-prev');
        const nextBtn = lightbox.querySelector('.lightbox-next');
        const itemNodes = document.querySelectorAll('[data-lightbox-item], #gallery-grid .gallery-item');
        const items = Array.from(new Set(Array.from(itemNodes))).filter((item) => item.querySelector('img'));
        let currentIndex = 0;
        let lightboxFocusTrapHandler = null;

        function enableLightboxFocusTrap() {
            const focusable = lightbox.querySelectorAll('button, [tabindex]:not([tabindex="-1"])');
            if (!focusable.length) return;
            const first = focusable[0];
            const last = focusable[focusable.length - 1];
            first.focus();

            lightboxFocusTrapHandler = (e) => {
                if (e.key === 'Tab') {
                    if (e.shiftKey) {
                        if (document.activeElement === first) {
                            e.preventDefault();
                            last.focus();
                        }
                    } else {
                        if (document.activeElement === last) {
                            e.preventDefault();
                            first.focus();
                        }
                    }
                }
            };
            document.addEventListener('keydown', lightboxFocusTrapHandler);
        }

        function disableLightboxFocusTrap() {
            if (lightboxFocusTrapHandler) {
                document.removeEventListener('keydown', lightboxFocusTrapHandler);
            }
            lightboxFocusTrapHandler = null;
        }

        function showLightbox(index) {
            const item = items[index];
            if (!item) return;
            const img = item.querySelector('img');
            lbImage.src = img.getAttribute('data-full') || img.src;
            lbImage.alt = img.alt || '';
            lbCaption.textContent = item.getAttribute('data-caption') || item.querySelector('[data-lightbox-caption] span')?.textContent || item.querySelector('.gallery-overlay span')?.textContent || img.alt || '';
            lightbox.setAttribute('aria-hidden', 'false');
            lightbox.style.display = 'flex';
            currentIndex = index;
            document.body.style.overflow = 'hidden';
            enableLightboxFocusTrap();
        }

        function hideLightbox() {
            lightbox.setAttribute('aria-hidden', 'true');
            lightbox.style.display = 'none';
            document.body.style.overflow = '';
            disableLightboxFocusTrap();
        }

        items.forEach((it, idx) => {
            it.addEventListener('click', () => showLightbox(idx));
            it.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    showLightbox(idx);
                }
            });
        });

        closeBtn?.addEventListener('click', hideLightbox);
        prevBtn?.addEventListener('click', (e) => {
            e.stopPropagation();
            showLightbox((currentIndex - 1 + items.length) % items.length);
        });
        nextBtn?.addEventListener('click', (e) => {
            e.stopPropagation();
            showLightbox((currentIndex + 1) % items.length);
        });
        lightbox.addEventListener('click', (e) => { if (e.target === lightbox) hideLightbox(); });
        document.addEventListener('keydown', (e) => {
            if (items.length && lightbox.style.display === 'flex') {
                if (e.key === 'Escape') hideLightbox();
                if (e.key === 'ArrowLeft') showLightbox((currentIndex - 1 + items.length) % items.length);
                if (e.key === 'ArrowRight') showLightbox((currentIndex + 1) % items.length);
            }
        });
    }
});
