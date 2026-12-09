// Rent & Wear - Vanilla JavaScript Client-Side Logic
// Handles form validation, dynamic price calculations, and Role-Based UI navigation

// Daily rental rates in INR for each catalog item
const RENTAL_RATES = {
    // Dresses
    "Evening Dress": 600,
    "Party Dress": 649,
    "Velvet Cocktail Dress": 899,
    "Floral Maxi Dress": 549,
    "Sequined Mermaid Gown": 949,

    // Sarees
    "Designer Saree": 1300,
    "Silk Saree": 1099,
    "Banarasi Brocade Saree": 1499,
    "Georgette Sequin Saree": 999,
    "Kanjivaram Temple Saree": 1649,

    // Suits
    "Formal Suit": 1599,
    "Party Suit": 1299,
    "Classic Tuxedo Suit": 1899,
    "Royal Bandhgala Suit": 1449,
    "Double-Breasted Check Suit": 1699,

    // Sherwanis
    "Wedding Sherwani": 1999,
    "Classic Sherwani": 1699,
    "Indo-Western Sherwani": 1799,
    "Royal Embroidered Sherwani": 2199,
    "Pastel Floral Sherwani": 1849
};

const SECURITY_DEPOSIT = 500; // Flat refundable security deposit in INR

// Global current user state
let CURRENT_USER = {
    authenticated: false,
    role: "guest",
    username: "",
    fullName: ""
};

// Global booking availability data (outfits and sizes)
let BOOKED_OUTFITS_DATA = {
    fullyBooked: [],
    bookedSizes: {}
};
let BOOKED_OUTFITS = [];

// Catalog of supported sizes for each outfit in Rent & Wear
const OUTFIT_SIZES_CATALOG = {
    "Evening Dress": ["S", "M", "L", "XL"],
    "Party Dress": ["S", "M", "L", "XL"],
    "Velvet Cocktail Dress": ["XS", "S", "M", "L"],
    "Floral Maxi Dress": ["S", "M", "L", "XL"],
    "Sequined Mermaid Gown": ["XS", "S", "M", "L"],
    "Designer Saree": ["Free Size"],
    "Silk Saree": ["Free Size"],
    "Banarasi Brocade Saree": ["Free Size"],
    "Georgette Sequin Saree": ["Free Size"],
    "Kanjivaram Temple Saree": ["Free Size"],
    "Formal Suit": ["S", "M", "L", "XL"],
    "Party Suit": ["S", "M", "L", "XL"],
    "Classic Tuxedo Suit": ["S", "M", "L", "XL"],
    "Royal Bandhgala Suit": ["S", "M", "L", "XL"],
    "Double-Breasted Check Suit": ["S", "M", "L", "XL"],
    "Wedding Sherwani": ["S", "M", "L", "XL"],
    "Classic Sherwani": ["S", "M", "L", "XL"],
    "Indo-Western Sherwani": ["S", "M", "L", "XL"],
    "Royal Embroidered Sherwani": ["S", "M", "L", "XL"],
    "Pastel Floral Sherwani": ["S", "M", "L", "XL"]
};

function getCatalogSizes(outfitName) {
    if (!outfitName) return ["S", "M", "L", "XL"];
    const key = Object.keys(OUTFIT_SIZES_CATALOG).find(k => k.toLowerCase() === outfitName.trim().toLowerCase());
    return key ? OUTFIT_SIZES_CATALOG[key] : ["S", "M", "L", "XL"];
}

function getBookedSizesForOutfit(outfitName) {
    if (!outfitName) return [];
    const nameLower = outfitName.trim().toLowerCase();
    return BOOKED_OUTFITS_DATA.bookedSizes[nameLower] || [];
}

function isSizeBookedForOutfit(outfitName, size) {
    if (!outfitName || !size) return false;
    const booked = getBookedSizesForOutfit(outfitName).map(s => s.toLowerCase());
    return booked.includes(size.trim().toLowerCase());
}

function isOutfitFullyBooked(outfitName) {
    if (!outfitName) return false;
    return BOOKED_OUTFITS_DATA.fullyBooked.includes(outfitName.trim().toLowerCase());
}

// 1. Toggle outfit details on the clothing catalog page
function showDetails(id) {
    const details = document.getElementById(id);
    if (!details) return;

    if (details.style.display === "block") {
        details.style.display = "none";
    } else {
        details.style.display = "block";
    }
}

// 2. Dynamic Real-Time Rental Price & Days Calculator
function updatePriceEstimate() {
    const clothingSelect = document.getElementById("clothing_type");
    const startDateInput = document.getElementById("start_date");
    const returnDateInput = document.getElementById("return_date");
    const estimateContainer = document.getElementById("estimate-container");

    if (!clothingSelect || !startDateInput || !returnDateInput || !estimateContainer) {
        return;
    }

    const selectedItem = clothingSelect.value;
    const startDateStr = startDateInput.value;
    const returnDateStr = returnDateInput.value;

    if (!selectedItem || !startDateStr || !returnDateStr) {
        estimateContainer.style.display = "none";
        return;
    }

    const start = new Date(startDateStr);
    const end = new Date(returnDateStr);

    if (end < start) {
        estimateContainer.style.display = "block";
        estimateContainer.innerHTML = `
            <div class="estimate-box error-box">
                <strong>Notice:</strong> Return date cannot be earlier than start date.
            </div>
        `;
        return;
    }

    // Calculate days (minimum 1 day)
    const diffTime = Math.abs(end - start);
    const diffDays = Math.max(1, Math.ceil(diffTime / (1000 * 60 * 60 * 24)));
    const dailyRate = RENTAL_RATES[selectedItem] || 800;
    const rentAmount = diffDays * dailyRate;
    const grandTotal = rentAmount + SECURITY_DEPOSIT;

    estimateContainer.style.display = "block";
    estimateContainer.innerHTML = `
        <div class="estimate-box">
            <h4>Live Price Estimate</h4>
            <div class="estimate-row">
                <span>Selected Outfit:</span>
                <strong>${selectedItem}</strong>
            </div>
            <div class="estimate-row">
                <span>Rental Duration:</span>
                <strong>${diffDays} day${diffDays > 1 ? "s" : ""}</strong>
            </div>
            <div class="estimate-row">
                <span>Daily Rate:</span>
                <strong>₹${dailyRate} / day</strong>
            </div>
            <div class="estimate-row">
                <span>Rental Subtotal:</span>
                <strong>₹${rentAmount}</strong>
            </div>
            <div class="estimate-row">
                <span>Refundable Deposit:</span>
                <strong>₹${SECURITY_DEPOSIT}</strong>
            </div>
            <hr class="estimate-divider">
            <div class="estimate-row total-row">
                <span>Estimated Total:</span>
                <strong class="price">₹${grandTotal}</strong>
            </div>
        </div>
    `;
}

// 3. Client-Side Form Validation (Executed before HTTP POST submission)
function validateForm(event) {
    // If admin is logged in, block booking
    if (CURRENT_USER.authenticated && CURRENT_USER.role === "admin") {
        alert("Administrators cannot place rental orders. Please log in with a Customer ('user') account to book outfits.");
        if (event) event.preventDefault();
        return false;
    }

    const name = document.getElementById("customer_name")?.value.trim();
    const email = document.getElementById("email")?.value.trim();
    const mobile = document.getElementById("mobile")?.value.trim();
    const address = document.getElementById("address")?.value.trim();
    const clothingType = document.getElementById("clothing_type")?.value;
    const startDate = document.getElementById("start_date")?.value;
    const returnDate = document.getElementById("return_date")?.value;
    const size = document.getElementById("size")?.value;

    let errors = [];

    if (!name || name.length < 3) {
        errors.push("Please enter your full name (minimum 3 characters).");
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!email || !emailRegex.test(email)) {
        errors.push("Please enter a valid email address (e.g. name@domain.com).");
    }

    const phoneRegex = /^[0-9]{10}$/;
    const cleanPhone = mobile ? mobile.replace(/[^0-9]/g, "") : "";
    if (!cleanPhone || cleanPhone.length !== 10) {
        errors.push("Please enter a valid 10-digit mobile number.");
    }

    if (!address || address.length < 5) {
        errors.push("Please enter a valid delivery address.");
    }

    if (!clothingType) {
        errors.push("Please select an outfit to rent.");
    } else if (isOutfitFullyBooked(clothingType)) {
        errors.push("The selected outfit ('" + clothingType + "') is completely booked across all available sizes. Please select a different outfit.");
    }

    if (!size) {
        errors.push("Please choose a clothing size.");
    } else if (clothingType && isSizeBookedForOutfit(clothingType, size)) {
        errors.push("The size ('" + size + "') for '" + clothingType + "' is already booked and locked. Please select another available size.");
    }

    if (!startDate || !returnDate) {
        errors.push("Please specify both rental start date and return date.");
    } else {
        const start = new Date(startDate);
        const end = new Date(returnDate);
        if (end < start) {
            errors.push("Return date must be equal to or after the rental start date.");
        }
    }

    const errorContainer = document.getElementById("form-errors");
    if (errors.length > 0) {
        if (event) event.preventDefault();
        if (errorContainer) {
            errorContainer.style.display = "block";
            errorContainer.innerHTML = `
                <div class="estimate-box error-box">
                    <h4 style="margin: 0 0 8px; color: #9b1c1c;">Please Correct The Following:</h4>
                    <ul style="margin: 0; padding-left: 20px;">
                        ${errors.map(err => `<li>${err}</li>`).join("")}
                    </ul>
                </div>
            `;
            errorContainer.scrollIntoView({ behavior: "smooth", block: "center" });
        } else {
            alert(errors.join("\n"));
        }
        return false;
    }

    if (errorContainer) {
        errorContainer.style.display = "none";
    }
    return true;
}

// 4. Initialize dynamic listeners & Role-Based Navigation
document.addEventListener("DOMContentLoaded", () => {
    // Role-based Navigation sync
    syncAuthNav();

    // Sync actively booked/locked outfits across catalog and form
    syncBookedOutfits();

    // Initialize clothing carousels
    initCarousels();

    // Date picker constraints & live price calculation
    const startDateInput = document.getElementById("start_date");
    const returnDateInput = document.getElementById("return_date");
    const clothingSelect = document.getElementById("clothing_type");

    if (startDateInput) {
        const today = new Date().toISOString().split("T")[0];
        startDateInput.min = today;

        startDateInput.addEventListener("change", () => {
            if (returnDateInput) {
                returnDateInput.min = startDateInput.value;
            }
            updatePriceEstimate();
        });
    }

    if (returnDateInput) {
        returnDateInput.addEventListener("change", updatePriceEstimate);
    }

    // Pre-select outfit from URL if clicked from clothing collection (e.g. rent.html?item=Evening%20Dress)
    const urlParams = new URLSearchParams(window.location.search);
    const selectedItemParam = urlParams.get("item");
    if (clothingSelect && selectedItemParam) {
        clothingSelect.value = selectedItemParam;
        updatePreferredSizeOptions();
    }

    if (selectedItemParam) {
        const guestLoginLink = document.querySelector("#guest-lock-container a[href*='auth.html']:not([href*='tab=signup'])");
        const guestSignupLink = document.querySelector("#guest-lock-container a[href*='tab=signup']");
        const target = encodeURIComponent("rent.html?item=" + encodeURIComponent(selectedItemParam));
        if (guestLoginLink) {
            guestLoginLink.href = "auth.html?redirect=" + target;
        }
        if (guestSignupLink) {
            guestSignupLink.href = "auth.html?tab=signup&redirect=" + target;
        }
    }

    updatePriceEstimate();
});

// 5. Role-Based Navigation & Session Synchronization
function syncAuthNav() {
    fetch("rental?action=session_info")
        .then(res => res.ok ? res.json() : null)
        .then(data => {
            if (!data) return;
            CURRENT_USER = data;
            applyRoleBasedUI(data);
        })
        .catch(err => {
            console.debug("Nav auth check:", err);
        });
}

function applyRoleBasedUI(user) {
    const navUserArea = document.getElementById("nav-user-area");
    const mainNav = document.getElementById("main-nav");
    const rentNavButton = document.querySelector("header .nav-button");
    const catalogRentButtons = document.querySelectorAll("a[href*='rent.html']");
    const guestLockContainer = document.getElementById("guest-lock-container");
    const rentForm = document.getElementById("rentalForm");

    if (user.authenticated) {
        // Build dynamic user area in header
        if (navUserArea) {
            const roleBadge = user.role === "admin" 
                ? `<span class="badge" style="background:#542b2b; color:white; padding:4px 8px; border-radius:12px; font-size:11px; margin-right:8px;">🛡️ ADMIN</span>`
                : `<span class="badge" style="background:#93593b; color:white; padding:4px 8px; border-radius:12px; font-size:11px; margin-right:8px;">👤 USER</span>`;

            navUserArea.innerHTML = `
                <div style="display:flex; align-items:center; gap:8px;">
                    ${roleBadge}
                    <span style="font-weight:bold; font-size:14px; color:#542b2b;">${escapeHtml(user.fullName || user.username)}</span>
                    <a href="rental?action=logout" class="button outline" style="padding:6px 12px; font-size:12px; margin:0; border-radius:15px;">Sign Out</a>
                </div>
            `;
        }

        // ROLE-BASED ACCESS:
        // 1. ADMIN ROLE:
        if (user.role === "admin") {
            const rentLink = document.getElementById("nav-rent-link");
            if (rentLink) rentLink.remove();

            const myBookingsLink = document.getElementById("nav-my-bookings");
            if (myBookingsLink) myBookingsLink.remove();

            if (mainNav && !document.getElementById("nav-all-bookings")) {
                const allBookingsLink = document.createElement("a");
                allBookingsLink.id = "nav-all-bookings";
                allBookingsLink.href = "rental?action=all";
                allBookingsLink.innerText = "All Bookings (Admin)";
                allBookingsLink.style.color = "#93593b";
                mainNav.appendChild(allBookingsLink);
            }

            catalogRentButtons.forEach(btn => {
                btn.style.display = "none";
            });

            if (guestLockContainer) {
                guestLockContainer.style.display = "none";
            }

            if (rentForm) {
                rentForm.style.display = "none";
                const adminNotice = document.createElement("div");
                adminNotice.className = "session-card cleared";
                adminNotice.style.maxWidth = "650px";
                adminNotice.style.margin = "20px auto 40px";
                adminNotice.innerHTML = `
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span>🛡️ <strong>Admin Account Active:</strong> As an Administrator, you manage store reservations at <a href="rental?action=all" style="font-weight:bold; text-decoration:underline;">All Bookings</a>. Rental reservations are reserved for customer accounts.</span>
                    </div>
                `;
                rentForm.parentNode.insertBefore(adminNotice, rentForm);
            }
        } 
        // 2. USER (CUSTOMER) ROLE:
        else if (user.role === "user") {
            const allBookingsLink = document.getElementById("nav-all-bookings");
            if (allBookingsLink) allBookingsLink.remove();

            if (mainNav && !document.getElementById("nav-rent-link")) {
                const rentLink = document.createElement("a");
                rentLink.id = "nav-rent-link";
                rentLink.href = "rent.html";
                rentLink.innerText = "Rent Now";
                rentLink.style.fontWeight = "bold";
                mainNav.appendChild(rentLink);
            }

            if (mainNav && !document.getElementById("nav-my-bookings")) {
                const myBookingsLink = document.createElement("a");
                myBookingsLink.id = "nav-my-bookings";
                myBookingsLink.href = "rental?action=my_bookings";
                myBookingsLink.innerText = "My Bookings";
                mainNav.appendChild(myBookingsLink);
            }

            // UNLOCK FORM FOR LOGGED-IN CUSTOMER:
            if (guestLockContainer) {
                guestLockContainer.style.display = "none";
            }
            if (rentForm) {
                rentForm.style.display = "block";
            }

            catalogRentButtons.forEach(btn => {
                btn.style.display = "inline-block";
            });

            // Auto-populate customer fields on rent.html and LOCK verified account fields
            const nameInput = document.getElementById("customer_name");
            const emailInput = document.getElementById("email");
            const mobileInput = document.getElementById("mobile");
            const addressInput = document.getElementById("address");

            if (nameInput) {
                const displayName = user.fullName || user.username || "";
                nameInput.value = displayName;
                nameInput.readOnly = true;
                nameInput.classList.add("input-locked");
                nameInput.title = "Full Name is linked to your verified account and cannot be modified.";
                const lockBadge = document.getElementById("customer_name_lock");
                if (lockBadge) lockBadge.style.display = "inline";
            }

            if (emailInput && user.email) {
                emailInput.value = user.email;
                emailInput.readOnly = true;
                emailInput.classList.add("input-locked");
                emailInput.title = "Email address is linked to your verified account.";
                const lockBadge = document.getElementById("email_lock");
                if (lockBadge) lockBadge.style.display = "inline";
            }

            if (mobileInput && user.mobile) {
                mobileInput.value = user.mobile;
                mobileInput.readOnly = true;
                mobileInput.classList.add("input-locked");
                mobileInput.title = "Phone number is linked to your verified account.";
                const lockBadge = document.getElementById("mobile_lock");
                if (lockBadge) lockBadge.style.display = "inline";
            }

            if (addressInput && !addressInput.value) {
                addressInput.value = user.address || "";
            }

            const sessionBanner = document.getElementById("session-banner");
            if (sessionBanner) {
                sessionBanner.style.display = "block";
                sessionBanner.className = "session-card active";
                sessionBanner.innerHTML = `
                    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
                        <div>
                            <span>👋 Welcome back, <strong>${escapeHtml(user.fullName || user.username)}</strong>! Your details are ready.</span>
                        </div>
                        <div>
                            <a href="rental?action=my_bookings" class="session-btn view">My Past Bookings</a>
                            <a href="rental?action=logout" class="session-btn clear">Sign Out</a>
                        </div>
                    </div>
                `;
            }
        }
    } else {
        // 3. UNAUTHENTICATED (GUEST):
        // Show login prompt card on rent.html, hide rental form
        if (guestLockContainer) {
            guestLockContainer.style.display = "block";
        }
        if (rentForm) {
            rentForm.style.display = "none";
        }

        if (navUserArea) {
            navUserArea.innerHTML = `
                <a href="auth.html" class="nav-button">Sign In / Sign Up</a>
            `;
        }

        const rentLink = document.getElementById("nav-rent-link");
        if (rentLink) rentLink.remove();

        const allBookingsLink = document.getElementById("nav-all-bookings");
        if (allBookingsLink) allBookingsLink.remove();

        const myBookingsLink = document.getElementById("nav-my-bookings");
        if (myBookingsLink) myBookingsLink.remove();
    }
}

function escapeHtml(str) {
    if (!str) return "";
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

// 5b. Active Outfit & Size Locking & Availability Synchronization
function syncBookedOutfits() {
    fetch("rental?action=booked_outfits")
        .then(res => res.ok ? res.json() : null)
        .then(data => {
            if (!data) return;
            BOOKED_OUTFITS_DATA.fullyBooked = (data.fullyBooked || data.booked || []).map(s => s.trim().toLowerCase());
            BOOKED_OUTFITS_DATA.bookedSizes = {};
            if (data.bookedSizes) {
                for (const [outfit, sizes] of Object.entries(data.bookedSizes)) {
                    BOOKED_OUTFITS_DATA.bookedSizes[outfit.trim().toLowerCase()] = sizes.map(s => s.trim());
                }
            }
            BOOKED_OUTFITS = BOOKED_OUTFITS_DATA.fullyBooked;
            applyBookedOutfitsUI(BOOKED_OUTFITS_DATA);
        })
        .catch(err => {
            console.debug("Booked outfits sync:", err);
        });
}

function applyBookedOutfitsUI(data) {
    // 1. Update Clothing Catalog Cards (clothing.html)
    const cards = document.querySelectorAll(".clothing-card");
    cards.forEach(card => {
        const titleEl = card.querySelector("h3");
        if (!titleEl) return;
        const outfitName = titleEl.innerText.trim();
        const isFullyBooked = isOutfitFullyBooked(outfitName);
        const bookedSizes = getBookedSizesForOutfit(outfitName);
        const allSizes = getCatalogSizes(outfitName);

        // Remove old ribbons and badges if re-applying
        const oldRibbon = card.querySelector(".card-booked-ribbon");
        if (oldRibbon) oldRibbon.remove();
        const oldPartial = card.querySelector(".card-partial-badge");
        if (oldPartial) oldPartial.remove();

        if (isFullyBooked) {
            card.classList.add("is-booked-card");
            const ribbon = document.createElement("div");
            ribbon.className = "card-booked-ribbon";
            ribbon.innerHTML = "🔒 Fully Booked";
            card.appendChild(ribbon);

            const rentBtn = card.querySelector("a[href*='rent.html']");
            if (rentBtn) {
                const lockedBtn = document.createElement("button");
                lockedBtn.type = "button";
                lockedBtn.className = "locked-outfit-btn";
                lockedBtn.disabled = true;
                lockedBtn.innerHTML = "🔒 Reserved / All Sizes Booked";
                rentBtn.replaceWith(lockedBtn);
            }
        } else if (bookedSizes.length > 0) {
            card.classList.remove("is-booked-card");
            // Outfit is available, but some specific sizes are reserved
            const detailsDiv = card.querySelector(".details");
            if (detailsDiv) {
                const availableSizes = allSizes.filter(sz => !bookedSizes.map(b => b.toLowerCase()).includes(sz.toLowerCase()));
                const partialBadge = document.createElement("div");
                partialBadge.className = "card-partial-badge";
                partialBadge.style.cssText = "margin: 6px 0; padding: 4px 8px; font-size: 11px; background: #fff8f5; border: 1px solid #ebdcd6; border-radius: 4px; color: #7a5851;";
                partialBadge.innerHTML = `🔒 <strong>Reserved Size:</strong> ${escapeHtml(bookedSizes.join(", "))} <br><span style="color:#03543f;">✓ Available Sizes: ${escapeHtml(availableSizes.join(", "))}</span>`;
                const rentLink = detailsDiv.querySelector("a[href*='rent.html']");
                if (rentLink) {
                    detailsDiv.insertBefore(partialBadge, rentLink);
                } else {
                    detailsDiv.appendChild(partialBadge);
                }
            }
        }
    });

    // 2. Update Rental Form Dropdown & Size Options (rent.html)
    const clothingSelect = document.getElementById("clothing_type");
    const sizeSelect = document.getElementById("size");

    if (clothingSelect) {
        Array.from(clothingSelect.options).forEach(opt => {
            if (!opt.value) return;
            const outfitName = opt.value.trim();
            const isFullyBooked = isOutfitFullyBooked(outfitName);
            const bookedSizes = getBookedSizesForOutfit(outfitName);
            const rawText = opt.dataset.baseText || opt.text.replace(/^[🔒\s]+/, "").replace(/\s*—\s*\[.*\]$/, "").replace(/\s*\(Sizes booked:.*\)$/, "");
            opt.dataset.baseText = rawText;

            if (isFullyBooked) {
                opt.disabled = true;
                opt.text = "🔒 " + rawText + " — [ALL SIZES BOOKED]";
                opt.style.color = "#999999";
                opt.style.backgroundColor = "#f9f4f1";
            } else if (bookedSizes.length > 0) {
                opt.disabled = false;
                opt.text = rawText + " (Booked: " + bookedSizes.join(", ") + ")";
                opt.style.color = "";
                opt.style.backgroundColor = "";
            } else {
                opt.disabled = false;
                opt.text = rawText;
                opt.style.color = "";
                opt.style.backgroundColor = "";
            }
        });

        // Initialize preferred size options for current selection
        updatePreferredSizeOptions();

        if (!clothingSelect.dataset.listenerAttached) {
            clothingSelect.dataset.listenerAttached = "true";
            clothingSelect.addEventListener("change", () => {
                updatePreferredSizeOptions();
                checkAvailabilityStatus();
            });
        }
    }

    if (sizeSelect && !sizeSelect.dataset.listenerAttached) {
        sizeSelect.dataset.listenerAttached = "true";
        sizeSelect.addEventListener("change", () => {
            checkAvailabilityStatus();
        });
    }
}

function updatePreferredSizeOptions() {
    const clothingSelect = document.getElementById("clothing_type");
    const sizeSelect = document.getElementById("size");
    const sizeHint = document.getElementById("size-availability-hint");
    if (!sizeSelect) return;

    const selectedOutfit = clothingSelect ? clothingSelect.value : "";
    const bookedSizes = getBookedSizesForOutfit(selectedOutfit).map(s => s.toLowerCase());
    const validSizes = getCatalogSizes(selectedOutfit);
    const validSizesLower = validSizes.map(s => s.toLowerCase());

    let hasAnyBooked = false;

    Array.from(sizeSelect.options).forEach(opt => {
        if (!opt.value) return;
        const baseSize = opt.dataset.baseSize || opt.value;
        opt.dataset.baseSize = baseSize;
        const sizeLower = baseSize.trim().toLowerCase();

        // Check if size is applicable for this outfit
        const isApplicable = !selectedOutfit || validSizesLower.includes(sizeLower);
        const isBooked = selectedOutfit && bookedSizes.includes(sizeLower);

        if (isBooked) {
            hasAnyBooked = true;
            opt.disabled = true;
            opt.text = `🔒 ${baseSize} — [ALREADY BOOKED]`;
            opt.style.color = "#999999";
            opt.style.backgroundColor = "#f9f4f1";
            // If the user currently had this size selected, deselect it
            if (sizeSelect.value === baseSize) {
                sizeSelect.value = "";
            }
        } else if (!isApplicable) {
            opt.disabled = true;
            opt.text = `${baseSize} (Not applicable for this outfit)`;
            opt.style.color = "#b0b0b0";
            opt.style.backgroundColor = "#fdfdfd";
            if (sizeSelect.value === baseSize) {
                sizeSelect.value = "";
            }
        } else {
            opt.disabled = false;
            opt.text = baseSize;
            opt.style.color = "";
            opt.style.backgroundColor = "";
        }
    });

    // Auto-select Free Size if it's the only available applicable size (e.g. Sarees)
    if (validSizes.length === 1 && validSizes[0] === "Free Size" && !bookedSizes.includes("free size")) {
        sizeSelect.value = "Free Size";
    }

    // Display size hint
    if (sizeHint) {
        if (selectedOutfit && hasAnyBooked) {
            const bookedNames = getBookedSizesForOutfit(selectedOutfit);
            const availableNames = validSizes.filter(s => !bookedSizes.includes(s.toLowerCase()));
            sizeHint.style.display = "block";
            sizeHint.innerHTML = `🔒 <strong>Size Note:</strong> Size(s) <strong>${escapeHtml(bookedNames.join(", "))}</strong> already reserved. <span style="color:#03543f; font-weight:600;">Available: ${escapeHtml(availableNames.join(", "))}</span>`;
        } else if (selectedOutfit && validSizes.length > 0) {
            sizeHint.style.display = "block";
            sizeHint.innerHTML = `✓ All sizes (<strong>${escapeHtml(validSizes.join(", "))}</strong>) are currently available for this outfit.`;
        } else {
            sizeHint.style.display = "none";
        }
    }

    checkAvailabilityStatus();
}

function checkAvailabilityStatus() {
    const clothingSelect = document.getElementById("clothing_type");
    const sizeSelect = document.getElementById("size");
    const rentForm = document.getElementById("rentalForm");
    const submitBtn = rentForm ? rentForm.querySelector("input[type='submit'], button[type='submit']") : null;
    const sizeLockBadge = document.getElementById("size_lock_badge");
    let warningBox = document.getElementById("outfit-locked-warning");

    const outfit = clothingSelect ? clothingSelect.value : "";
    const size = sizeSelect ? sizeSelect.value : "";

    const outfitFullyBooked = isOutfitFullyBooked(outfit);
    const sizeBooked = isSizeBookedForOutfit(outfit, size);

    if (sizeLockBadge) {
        sizeLockBadge.style.display = sizeBooked ? "inline" : "none";
    }

    if (outfit && outfitFullyBooked) {
        if (!warningBox && clothingSelect) {
            warningBox = document.createElement("div");
            warningBox.id = "outfit-locked-warning";
            warningBox.className = "estimate-box error-box";
            warningBox.style.marginBottom = "20px";
            clothingSelect.parentNode.insertBefore(warningBox, clothingSelect.nextSibling);
        }
        if (warningBox) {
            warningBox.style.display = "block";
            warningBox.innerHTML = `<strong>🔒 Outfit Fully Booked:</strong> '<strong>${escapeHtml(outfit)}</strong>' is already booked across all available sizes. Please choose a different outfit from our collection.`;
        }
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.style.opacity = "0.5";
            submitBtn.style.cursor = "not-allowed";
        }
    } else if (outfit && size && sizeBooked) {
        if (!warningBox && sizeSelect) {
            warningBox = document.createElement("div");
            warningBox.id = "outfit-locked-warning";
            warningBox.className = "estimate-box error-box";
            warningBox.style.marginBottom = "20px";
            sizeSelect.parentNode.insertBefore(warningBox, sizeSelect.nextSibling);
        }
        if (warningBox) {
            warningBox.style.display = "block";
            warningBox.innerHTML = `<strong>🔒 Size Locked:</strong> Size '<strong>${escapeHtml(size)}</strong>' for '<strong>${escapeHtml(outfit)}</strong>' is already reserved by another customer. Please select another available size.`;
        }
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.style.opacity = "0.5";
            submitBtn.style.cursor = "not-allowed";
        }
    } else {
        if (warningBox) warningBox.style.display = "none";
        if (submitBtn && (!CURRENT_USER.authenticated || CURRENT_USER.role !== "admin")) {
            submitBtn.disabled = false;
            submitBtn.style.opacity = "1";
            submitBtn.style.cursor = "pointer";
        }
    }
}

// 6. Interactive & Automatic Smooth Carousel Engine
const CAROUSEL_AUTOPLAY_TIMERS = {};

function scrollCarousel(trackId, direction) {
    const track = document.getElementById(trackId);
    if (!track) return;

    const cards = track.querySelectorAll(".clothing-card");
    if (!cards || cards.length === 0) return;

    // Dynamically calculate the horizontal step between cards
    let cardStep = 340;
    if (cards.length > 1) {
        cardStep = cards[1].offsetLeft - cards[0].offsetLeft;
    } else if (cards.length === 1) {
        cardStep = cards[0].offsetWidth + 22;
    }

    const maxScroll = Math.max(0, track.scrollWidth - track.clientWidth);
    const currentScroll = track.scrollLeft;

    if (direction > 0) {
        // Forward / Next: If at or near the end, wrap smoothly to the start
        if (currentScroll >= maxScroll - 25) {
            track.scrollTo({ left: 0, behavior: "smooth" });
        } else {
            track.scrollTo({ left: Math.min(maxScroll, currentScroll + cardStep), behavior: "smooth" });
        }
    } else {
        // Backward / Prev: If at or near the start, wrap smoothly to the end
        if (currentScroll <= 25) {
            track.scrollTo({ left: maxScroll, behavior: "smooth" });
        } else {
            track.scrollTo({ left: Math.max(0, currentScroll - cardStep), behavior: "smooth" });
        }
    }

    // Reset autoplay interval on manual user interaction
    restartAutoplay(trackId);
}

function startAutoplay(trackId, delayMs = 3800) {
    stopAutoplay(trackId);
    CAROUSEL_AUTOPLAY_TIMERS[trackId] = setInterval(() => {
        const track = document.getElementById(trackId);
        if (!track) return;
        // Only advance if the element is visible in the viewport/DOM
        if (track.offsetParent !== null) {
            scrollCarousel(trackId, 1);
        }
    }, delayMs);
}

function stopAutoplay(trackId) {
    if (CAROUSEL_AUTOPLAY_TIMERS[trackId]) {
        clearInterval(CAROUSEL_AUTOPLAY_TIMERS[trackId]);
        delete CAROUSEL_AUTOPLAY_TIMERS[trackId];
    }
}

function restartAutoplay(trackId) {
    stopAutoplay(trackId);
    startAutoplay(trackId, 4500);
}

function getCarouselScrollPositions(track) {
    if (!track) return [];
    const cards = track.querySelectorAll(".clothing-card");
    if (!cards || cards.length === 0) return [];

    let cardStep = 340;
    if (cards.length > 1) {
        cardStep = cards[1].offsetLeft - cards[0].offsetLeft;
    } else if (cards.length === 1) {
        cardStep = cards[0].offsetWidth + 25;
    }

    const maxScroll = Math.max(0, track.scrollWidth - track.clientWidth);
    if (maxScroll <= 15) return [];

    const positions = [0];
    let pos = cardStep;
    while (pos < maxScroll - 25) {
        positions.push(pos);
        pos += cardStep;
    }
    positions.push(maxScroll);
    return positions;
}

function updateActiveDot(track, dotsContainer) {
    if (!track || !dotsContainer) return;
    const dots = dotsContainer.querySelectorAll(".carousel-dot");
    if (!dots || dots.length === 0) return;

    const positions = getCarouselScrollPositions(track);
    if (positions.length === 0) return;

    let closestIdx = 0;
    let minDiff = Infinity;
    const currentScroll = track.scrollLeft;

    positions.forEach((pos, idx) => {
        const diff = Math.abs(currentScroll - pos);
        if (diff < minDiff) {
            minDiff = diff;
            closestIdx = idx;
        }
    });

    dots.forEach((dot, idx) => {
        if (idx === closestIdx) {
            dot.classList.add("active");
        } else {
            dot.classList.remove("active");
        }
    });
}

function renderCarouselDots(track, dotsContainer, trackId) {
    if (!track || !dotsContainer) return;
    const positions = getCarouselScrollPositions(track);
    dotsContainer.innerHTML = "";

    if (positions.length <= 1) {
        return; // No dots needed if all cards fit on screen without scrolling
    }

    positions.forEach((targetScroll, idx) => {
        const dot = document.createElement("button");
        dot.type = "button";
        dot.className = "carousel-dot" + (idx === 0 ? " active" : "");
        dot.setAttribute("aria-label", `Jump to slide ${idx + 1} of ${positions.length}`);
        dot.tabIndex = -1; // Prevent browser focus outline ring

        dot.addEventListener("click", (e) => {
            e.preventDefault();
            e.stopPropagation();
            dot.blur();
            track.scrollTo({ left: targetScroll, behavior: "smooth" });
            if (trackId) restartAutoplay(trackId);
        });

        dotsContainer.appendChild(dot);
    });
}

function initCarousels() {
    const tracks = document.querySelectorAll(".carousel-track");
    let staggerOffset = 0;

    tracks.forEach((track) => {
        const trackId = track.id;
        if (!trackId) return;

        const section = track.closest(".carousel-section") || track.parentElement;
        const prevBtn = section ? section.querySelector(".prev-btn") : null;
        const nextBtn = section ? section.querySelector(".next-btn") : null;
        const dotsContainer = section ? section.querySelector(".carousel-dots") : null;

        // Ensure buttons are never disabled so clicks ALWAYS respond instantly
        if (prevBtn) {
            prevBtn.removeAttribute("disabled");
            prevBtn.onclick = (e) => {
                e.preventDefault();
                scrollCarousel(trackId, -1);
            };
        }
        if (nextBtn) {
            nextBtn.removeAttribute("disabled");
            nextBtn.onclick = (e) => {
                e.preventDefault();
                scrollCarousel(trackId, 1);
            };
        }

        // Render clean, exact dots matching the accessible scroll positions
        if (dotsContainer) {
            renderCarouselDots(track, dotsContainer, trackId);
            track.addEventListener("scroll", () => updateActiveDot(track, dotsContainer), { passive: true });
        }

        // Hover & Touch listeners: Pause autoplay on interaction, resume on leave
        if (section) {
            section.addEventListener("mouseenter", () => stopAutoplay(trackId));
            section.addEventListener("mouseleave", () => startAutoplay(trackId, 3600));
            section.addEventListener("touchstart", () => stopAutoplay(trackId), { passive: true });
            section.addEventListener("touchend", () => restartAutoplay(trackId), { passive: true });
        }

        // Staggered autoplay initialization so multiple carousels don't jump simultaneously
        const startDelay = 2500 + staggerOffset;
        staggerOffset += 900;
        setTimeout(() => {
            startAutoplay(trackId, 3600);
        }, startDelay);
    });

    // Window resize listener: Rebuild dots dynamically if viewport width changes
    let resizeTimer = null;
    window.addEventListener("resize", () => {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(() => {
            tracks.forEach((track) => {
                const section = track.closest(".carousel-section") || track.parentElement;
                const dotsContainer = section ? section.querySelector(".carousel-dots") : null;
                if (dotsContainer) {
                    renderCarouselDots(track, dotsContainer, track.id);
                    updateActiveDot(track, dotsContainer);
                }
            });
        }, 150);
    });
}