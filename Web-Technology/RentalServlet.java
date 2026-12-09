import java.io.IOException;
import java.io.PrintWriter;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.*;
import javax.servlet.ServletException;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import javax.servlet.http.HttpSession;

/**
 * RentalServlet - Java Servlet for Rent & Wear
 * Features:
 *  - Authentication & Signup/Login with SQLite Persistence
 *  - Role-Based Access Control (RBAC):
 *      * 'user' can browse, rent outfits, and view their own reservations.
 *      * 'admin' can view administrative analytics, overview, and ALL bookings.
 *      * Unauthenticated users attempting to rent or access admin areas are guided to login.
 *  - REST-like session APIs for dynamic frontend navbar and auto-fill.
 */
@WebServlet(name = "RentalServlet", urlPatterns = {"/rental", "/RentalServlet"})
public class RentalServlet extends HttpServlet {

    private static final long serialVersionUID = 1L;

    private static final Map<String, Integer> PRICING = new HashMap<>();
    private static final int SECURITY_DEPOSIT = 500;

    static {
        // Daily rental rates in INR for all catalog outfits
        // Dresses
        PRICING.put("Evening Dress", 600);
        PRICING.put("Party Dress", 649);
        PRICING.put("Velvet Cocktail Dress", 899);
        PRICING.put("Floral Maxi Dress", 549);
        PRICING.put("Sequined Mermaid Gown", 949);

        // Sarees
        PRICING.put("Designer Saree", 1300);
        PRICING.put("Silk Saree", 1099);
        PRICING.put("Banarasi Brocade Saree", 1499);
        PRICING.put("Georgette Sequin Saree", 999);
        PRICING.put("Kanjivaram Temple Saree", 1649);

        // Suits
        PRICING.put("Formal Suit", 1599);
        PRICING.put("Party Suit", 1299);
        PRICING.put("Classic Tuxedo Suit", 1899);
        PRICING.put("Royal Bandhgala Suit", 1449);
        PRICING.put("Double-Breasted Check Suit", 1699);

        // Sherwanis
        PRICING.put("Wedding Sherwani", 1999);
        PRICING.put("Classic Sherwani", 1699);
        PRICING.put("Indo-Western Sherwani", 1799);
        PRICING.put("Royal Embroidered Sherwani", 2199);
        PRICING.put("Pastel Floral Sherwani", 1849);
    }

    /**
     * HTTP POST: Handles user Login, Signup, and Rental Form Submissions
     */
    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        request.setCharacterEncoding("UTF-8");
        String action = request.getParameter("action");

        // 1. Process User Signup
        if ("signup".equalsIgnoreCase(action)) {
            handleSignup(request, response);
            return;
        }

        // 2. Process User Login
        if ("login".equalsIgnoreCase(action)) {
            handleLogin(request, response);
            return;
        }

        // 3. Process Rental Booking Form Submission
        handleBooking(request, response);
    }

    private void handleSignup(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        String username = request.getParameter("username");
        String password = request.getParameter("password");
        String confirmPassword = request.getParameter("confirm_password");
        String role = request.getParameter("role");
        String fullName = request.getParameter("full_name");
        String email = request.getParameter("email");
        String mobile = request.getParameter("mobile");
        String address = request.getParameter("address");

        if (username == null || username.trim().length() < 3) {
            sendErrorResponse(response, "Username must be at least 3 characters long.");
            return;
        }
        if (password == null || password.length() < 4) {
            sendErrorResponse(response, "Password must be at least 4 characters long.");
            return;
        }
        if (confirmPassword != null && !password.equals(confirmPassword)) {
            sendErrorResponse(response, "Passwords do not match. Please verify.");
            return;
        }
        // Sign up creates Customer ('user') accounts
        String assignedRole = "user";
        if (fullName == null || fullName.trim().isEmpty()) {
            fullName = username.trim();
        }
        if (email == null) email = "";
        if (mobile == null) mobile = "";
        if (address == null) address = "";

        if (DB.usernameExists(username)) {
            sendErrorResponse(response, "Username '" + escape(username) + "' is already taken. Please choose another username or log in.");
            return;
        }

        boolean created = DB.registerUser(username, password, assignedRole, fullName, email, mobile, address);

        if (!created) {
            sendErrorResponse(response, "Failed to create account due to a database error. Please try again.");
            return;
        }

        // Auto login newly registered customer
        DB.User user = DB.authenticate(username, password);
        if (user != null) {
            setupUserSession(request.getSession(true), user);
        }

        String redirectTarget = request.getParameter("redirect");
        if (redirectTarget != null && !redirectTarget.trim().isEmpty() && !redirectTarget.contains("://")) {
            response.sendRedirect(redirectTarget);
        } else {
            response.sendRedirect("rent.html?registered=true");
        }
    }

    private void handleLogin(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        String username = request.getParameter("username");
        String password = request.getParameter("password");
        String redirectTarget = request.getParameter("redirect");

        if (username == null || password == null) {
            sendErrorResponse(response, "Please provide both username and password.");
            return;
        }

        DB.User user = DB.authenticate(username, password);
        if (user == null) {
            sendErrorResponse(response, "Invalid username or password. Please verify your credentials or sign up for a new account.");
            return;
        }

        HttpSession session = request.getSession(true);
        setupUserSession(session, user);

        if (redirectTarget != null && !redirectTarget.trim().isEmpty() && !redirectTarget.contains("://")) {
            response.sendRedirect(redirectTarget);
        } else if (user.isAdmin()) {
            response.sendRedirect("rental?action=all");
        } else {
            response.sendRedirect("rent.html");
        }
    }

    private void setupUserSession(HttpSession session, DB.User user) {
        session.setAttribute("userAuth", true);
        session.setAttribute("userId", user.id);
        session.setAttribute("username", user.username);
        session.setAttribute("userRole", user.role); // "admin" or "user"
        session.setAttribute("userName", user.fullName);
        session.setAttribute("userEmail", user.email);
        session.setAttribute("userMobile", user.mobile);
        session.setAttribute("userAddress", user.address);
    }

    private void handleBooking(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        HttpSession session = request.getSession(false);
        String sessionRole = (session != null) ? (String) session.getAttribute("userRole") : null;
        String sessionUser = (session != null) ? (String) session.getAttribute("username") : null;

        // Role-Based Guard: Users must be logged in to book rentals
        if (sessionUser == null || sessionRole == null) {
            response.sendRedirect("auth.html?error=login_required&redirect=rent.html");
            return;
        }

        // Role-Based Guard: Admins manage bookings, users place bookings
        if ("admin".equalsIgnoreCase(sessionRole)) {
            sendErrorResponse(response, "Administrators cannot book rentals from this account. Please use a Customer ('user') account to place orders.");
            return;
        }

        // Enforce verified account customer details from database
        DB.User dbUser = DB.getUserByUsername(sessionUser);
        String reqName = request.getParameter("customer_name");
        String customerName = (reqName != null && !reqName.trim().isEmpty())
                              ? reqName.trim()
                              : (dbUser != null && dbUser.fullName != null && !dbUser.fullName.trim().isEmpty() 
                                 ? dbUser.fullName.trim() 
                                 : sessionUser);
        String reqEmail = request.getParameter("email");
        String email = (reqEmail != null && !reqEmail.trim().isEmpty())
                       ? reqEmail.trim()
                       : (dbUser != null && dbUser.email != null && !dbUser.email.trim().isEmpty()
                          ? dbUser.email.trim()
                          : (String) session.getAttribute("userEmail"));
        String reqMobile = request.getParameter("mobile");
        String mobile = (reqMobile != null && !reqMobile.trim().isEmpty())
                        ? reqMobile.trim()
                        : (dbUser != null && dbUser.mobile != null && !dbUser.mobile.trim().isEmpty()
                           ? dbUser.mobile.trim()
                           : (String) session.getAttribute("userMobile"));
        String address = request.getParameter("address");
        String clothingType = request.getParameter("clothing_type");
        String size = request.getParameter("size");
        String startDateStr = request.getParameter("start_date");
        String returnDateStr = request.getParameter("return_date");

        if (customerName == null || customerName.trim().isEmpty() ||
            email == null || mobile == null || clothingType == null ||
            startDateStr == null || returnDateStr == null) {
            sendErrorResponse(response, "All fields are required. Please go back and complete the form.");
            return;
        }

        // Enforce Outfit and Size Locking: Prevent booking if this outfit in this size is already booked/locked
        if (DB.isClothingSizeBooked(clothingType, size)) {
            sendErrorResponse(response, "The outfit '" + escape(clothingType) + "' in size '" + escape(size) + "' is already booked and locked. Another customer has reserved this size. Please select a different available size or another outfit.");
            return;
        }

        if (DB.isClothingFullyBooked(clothingType)) {
            sendErrorResponse(response, "The outfit '" + escape(clothingType) + "' is completely booked across all available sizes. Please select a different outfit from our collection.");
            return;
        }

        // Update profile in DB if user provided their initial name/phone on first booking
        DB.updateUserProfile(sessionUser, customerName, email, mobile, address);

        long rentalDays = 1;
        try {
            LocalDate start = LocalDate.parse(startDateStr);
            LocalDate end = LocalDate.parse(returnDateStr);
            if (end.isBefore(start)) {
                sendErrorResponse(response, "Return date cannot be earlier than start date.");
                return;
            }
            rentalDays = Math.max(1, ChronoUnit.DAYS.between(start, end));
        } catch (Exception e) {
            sendErrorResponse(response, "Invalid date format provided.");
            return;
        }

        int dailyRate = PRICING.getOrDefault(clothingType, 800);
        int rentSubtotal = (int) (rentalDays * dailyRate);
        int grandTotal = rentSubtotal + SECURITY_DEPOSIT;

        int randomId = 1000 + new Random().nextInt(9000);
        String bookingId = "RW-2026-" + randomId;

        RentalRecord record = new RentalRecord(
            bookingId, customerName, email, mobile, address,
            clothingType, size, startDateStr, returnDateStr,
            (int) rentalDays, dailyRate, rentSubtotal, SECURITY_DEPOSIT, grandTotal, "Confirmed"
        );
        record.username = sessionUser != null ? sessionUser : "guest";

        // Save into persistent SQLite Database
        DB.saveRental(record);

        // Update session context
        HttpSession activeSession = request.getSession(true);
        activeSession.setAttribute("userName", customerName);
        activeSession.setAttribute("userEmail", email);
        activeSession.setAttribute("userMobile", mobile);
        activeSession.setAttribute("userAddress", address);
        activeSession.setAttribute("lastBookingId", bookingId);
        activeSession.setAttribute("lastOutfit", clothingType);
        activeSession.setAttribute("lastTotal", grandTotal);

        // Redirect customer directly to My Bookings with confirmed status and booking reference
        response.sendRedirect("rental?action=my_bookings&booked=true&booking_id=" + record.bookingId);
    }

    private void renderInvoice(HttpServletResponse response, RentalRecord record, long rentalDays) throws IOException {
        renderOfficialInvoice(response, record, false);
    }

    private void renderOfficialInvoice(HttpServletResponse response, RentalRecord record, boolean isDownload) throws IOException {
        response.setContentType("text/html;charset=UTF-8");
        if (isDownload) {
            response.setHeader("Content-Disposition", "attachment; filename=\"RentAndWear_Invoice_" + record.bookingId + ".html\"");
        }
        PrintWriter out = response.getWriter();

        out.println("<!DOCTYPE html>");
        out.println("<html lang='en'>");
        out.println("<head>");
        out.println("    <meta charset='UTF-8'>");
        out.println("    <meta name='viewport' content='width=device-width, initial-scale=1.0'>");
        out.println("    <title>Official Invoice - " + escape(record.bookingId) + " - Rent & Wear</title>");
        out.println("    <style>");
        out.println("        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #fbf9f8; color: #222; margin: 0; padding: 25px 15px; }");
        out.println("        .invoice-card { max-width: 820px; margin: 0 auto; background: #ffffff; border: 1px solid #d8bdbc; padding: 35px 40px; box-shadow: 0 4px 18px rgba(0,0,0,0.06); }");
        out.println("        .inv-top-bar { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 2px solid #542b2b; padding-bottom: 20px; margin-bottom: 25px; flex-wrap: wrap; gap: 15px; }");
        out.println("        .inv-brand { font-family: Georgia, serif; font-size: 32px; font-weight: bold; color: #542b2b; margin: 0; }");
        out.println("        .inv-brand span { color: #93593b; }");
        out.println("        .inv-subtitle { font-size: 13px; color: #736762; margin: 4px 0 0; }");
        out.println("        .inv-status-box { text-align: right; }");
        out.println("        .inv-badge { display: inline-block; padding: 5px 14px; border-radius: 12px; font-size: 13px; font-weight: bold; background: #def7ec; color: #03543f; }");
        out.println("        .inv-id-text { font-size: 14px; font-weight: bold; color: #542b2b; margin: 8px 0 2px; }");
        out.println("        .inv-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; background: #fdfaf8; border: 1px solid #eee4e1; padding: 20px; margin-bottom: 25px; }");
        out.println("        .inv-col h4 { margin: 0 0 10px; color: #542b2b; font-family: Georgia, serif; font-size: 16px; border-bottom: 1px dashed #d8bdbc; padding-bottom: 5px; }");
        out.println("        .inv-col p { margin: 5px 0; font-size: 13.5px; color: #444; line-height: 1.4; }");
        out.println("        .inv-col strong { color: #222; }");
        out.println("        .inv-table { width: 100%; border-collapse: collapse; margin-bottom: 25px; }");
        out.println("        .inv-table th { background-color: #542b2b; color: #ffffff; padding: 12px 14px; text-align: left; font-family: Georgia, serif; font-size: 13.5px; }");
        out.println("        .inv-table td { padding: 12px 14px; border-bottom: 1px solid #eee4e1; font-size: 13.5px; }");
        out.println("        .inv-table tfoot td { font-weight: bold; border-top: 2px solid #542b2b; font-size: 15px; }");
        out.println("        .inv-total-price { color: #93593b; font-size: 18px !important; }");
        out.println("        .inv-notes { background: #faf4ee; border-left: 4px solid #93593b; padding: 12px 16px; font-size: 13px; color: #614646; margin-bottom: 25px; line-height: 1.5; }");
        out.println("        .inv-footer { text-align: center; font-size: 12px; color: #888; border-top: 1px solid #eee4e1; padding-top: 15px; }");
        out.println("        .no-print { display: flex; gap: 12px; margin-bottom: 25px; max-width: 820px; margin-left: auto; margin-right: auto; flex-wrap: wrap; }");
        out.println("        .btn { display: inline-flex; align-items: center; gap: 6px; padding: 9px 18px; border-radius: 4px; font-size: 13px; font-weight: 600; text-decoration: none; cursor: pointer; transition: all 0.2s; border: none; }");
        out.println("        .btn-primary { background: #542b2b; color: #fff; }");
        out.println("        .btn-primary:hover { background: #7a3a3a; }");
        out.println("        .btn-secondary { background: #93593b; color: #fff; }");
        out.println("        .btn-secondary:hover { background: #75422a; }");
        out.println("        .btn-outline { background: #fff; color: #542b2b; border: 1px solid #d8bdbc; }");
        out.println("        .btn-outline:hover { background: #f7ede8; }");
        out.println("        @media print { .no-print { display: none !important; } body { padding: 0; background: #fff; } .invoice-card { box-shadow: none; border: none; padding: 0; } }");
        out.println("        @media (max-width: 600px) { .inv-grid { grid-template-columns: 1fr; } .invoice-card { padding: 20px; } }");
        out.println("    </style>");
        out.println("</head>");
        out.println("<body>");

        // Action Toolbar
        out.println("<div class='no-print'>");
        out.println("    <button onclick='window.print()' class='btn btn-primary'>🖨️ Print / Save as PDF</button>");
        out.println("    <a href='rental?action=download_invoice&booking_id=" + escape(record.bookingId) + "' class='btn btn-secondary'>📥 Download Official PDF</a>");
        out.println("    <a href='rental?action=my_bookings' class='btn btn-outline'>📋 My Bookings</a>");
        out.println("    <a href='index.html' class='btn btn-outline'>🏠 Home</a>");
        out.println("</div>");

        out.println("<div class='invoice-card'>");
        out.println("    <div class='inv-top-bar'>");
        out.println("        <div>");
        out.println("            <h1 class='inv-brand'>Rent <span>& Wear</span></h1>");
        out.println("            <p class='inv-subtitle'>Luxury Designer & Ethnic Wear Rentals</p>");
        out.println("            <p style='margin: 4px 0 0; font-size: 12px; color: #736762;'>102 Heritage Arcade, MG Road, Mumbai - 400001 | Tel: +91 98765 43210</p>");
        out.println("        </div>");
        out.println("        <div class='inv-status-box'>");
        out.println("            <span class='inv-badge'>● " + escape(record.status) + "</span>");
        out.println("            <div class='inv-id-text'>BOOKING #" + escape(record.bookingId) + "</div>");
        out.println("            <div style='font-size: 12px; color: #736762;'>Invoice ID: INV-" + escape(record.bookingId) + "</div>");
        out.println("        </div>");
        out.println("    </div>");

        out.println("    <div class='inv-grid'>");
        out.println("        <div class='inv-col'>");
        out.println("            <h4>Billed Customer Information</h4>");
        out.println("            <p><strong>Customer Name:</strong> " + escape(record.customerName) + "</p>");
        out.println("            <p><strong>Account Username:</strong> " + escape(record.username != null ? record.username : "guest") + "</p>");
        out.println("            <p><strong>Contact Phone:</strong> " + escape(record.mobile) + "</p>");
        out.println("            <p><strong>Email Address:</strong> " + escape(record.email) + "</p>");
        out.println("            <p><strong>Delivery Address:</strong> " + escape(record.address) + "</p>");
        out.println("        </div>");
        out.println("        <div class='inv-col'>");
        out.println("            <h4>Rental Reservation Schedule</h4>");
        out.println("            <p><strong>Outfit Selected:</strong> " + escape(record.clothingType) + "</p>");
        out.println("            <p><strong>Size:</strong> " + escape(record.size) + "</p>");
        out.println("            <p><strong>Rental Start:</strong> " + escape(record.startDate) + "</p>");
        out.println("            <p><strong>Return Date:</strong> " + escape(record.returnDate) + "</p>");
        out.println("            <p><strong>Total Duration:</strong> " + record.rentalDays + " Day(s)</p>");
        out.println("        </div>");
        out.println("    </div>");

        out.println("    <table class='inv-table'>");
        out.println("        <thead>");
        out.println("            <tr>");
        out.println("                <th>Item Description</th>");
        out.println("                <th>Size</th>");
        out.println("                <th>Rental Period</th>");
        out.println("                <th>Days</th>");
        out.println("                <th>Rate/Day</th>");
        out.println("                <th style='text-align: right;'>Amount (₹)</th>");
        out.println("            </tr>");
        out.println("        </thead>");
        out.println("        <tbody>");
        out.println("            <tr>");
        out.println("                <td><strong>" + escape(record.clothingType) + "</strong></td>");
        out.println("                <td>" + escape(record.size) + "</td>");
        out.println("                <td>" + escape(record.startDate) + " to " + escape(record.returnDate) + "</td>");
        out.println("                <td>" + record.rentalDays + "</td>");
        out.println("                <td>₹" + record.dailyRate + "</td>");
        out.println("                <td style='text-align: right;'>₹" + record.rentSubtotal + "</td>");
        out.println("            </tr>");
        out.println("            <tr>");
        out.println("                <td colspan='5' style='text-align: right; color: #736762;'>Refundable Security Deposit (100% Refundable):</td>");
        out.println("                <td style='text-align: right;'>₹" + record.deposit + "</td>");
        out.println("            </tr>");
        out.println("            <tr>");
        out.println("                <td colspan='5' style='text-align: right; color: #736762;'>Express Sanitized Courier & Protective Bag:</td>");
        out.println("                <td style='text-align: right; color: #03543f; font-weight: bold;'>Complimentary (₹0)</td>");
        out.println("            </tr>");
        out.println("        </tbody>");
        out.println("        <tfoot>");
        out.println("            <tr>");
        out.println("                <td colspan='5' style='text-align: right;'>Total Paid:</td>");
        out.println("                <td style='text-align: right;' class='inv-total-price'>₹" + record.totalPrice + "</td>");
        out.println("            </tr>");
        out.println("        </tfoot>");
        out.println("    </table>");

        out.println("    <div class='inv-notes'>");
        out.println("        <strong>🛡️ Deposit & Care Guidelines:</strong><br>");
        out.println("        • The security deposit of <strong>₹" + record.deposit + "</strong> is held safely and will be refunded back to the original payment mode within 48 hours of return inspection.<br>");
        out.println("        • Complimentary eco-friendly dry cleaning is covered by Rent & Wear. Please do not wash or iron delicate fabrics at home.");
        out.println("    </div>");

        out.println("    <div class='inv-footer'>");
        out.println("        <p style='margin: 0;'>Thank you for choosing <strong>Rent & Wear</strong>. For billing questions or wardrobe assistance, contact support@rentandwear.com</p>");
        out.println("        <p style='margin: 4px 0 0;'>This is a computer-generated tax invoice and requires no physical signature.</p>");
        out.println("    </div>");
        out.println("</div>");
        out.println("</body>");
        out.println("</html>");
    }

    /**
     * HTTP GET: Status inquiry, All Bookings (Admin Only), Session API, Logout, Invoices
     */
    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        String action = request.getParameter("action");
        String query = request.getParameter("query");

        // 1. Logout
        if ("logout".equalsIgnoreCase(action)) {
            HttpSession session = request.getSession(false);
            if (session != null) {
                session.invalidate();
            }
            response.sendRedirect("auth.html?logged_out=true");
            return;
        }

        // 2. Session Info JSON API
        if ("session_info".equalsIgnoreCase(action)) {
            handleSessionInfoJson(request, response);
            return;
        }

        // 2b. Booked Outfits & Sizes JSON API (Active Outfit & Size Locking)
        if ("booked_outfits".equalsIgnoreCase(action)) {
            response.setContentType("application/json;charset=UTF-8");
            PrintWriter out = response.getWriter();
            Set<String> fullyBooked = DB.getFullyBookedClothingTypes();
            Map<String, Set<String>> bookedSizes = DB.getBookedOutfitSizes();

            StringBuilder sb = new StringBuilder();
            sb.append("{");
            sb.append("\"fullyBooked\":[");
            int i = 0;
            for (String b : fullyBooked) {
                if (i > 0) sb.append(",");
                sb.append("\"").append(escapeJson(b)).append("\"");
                i++;
            }
            sb.append("],");
            sb.append("\"booked\":[");
            i = 0;
            for (String b : fullyBooked) {
                if (i > 0) sb.append(",");
                sb.append("\"").append(escapeJson(b)).append("\"");
                i++;
            }
            sb.append("],");
            sb.append("\"bookedSizes\":{");
            int outfitIdx = 0;
            for (Map.Entry<String, Set<String>> entry : bookedSizes.entrySet()) {
                if (outfitIdx > 0) sb.append(",");
                sb.append("\"").append(escapeJson(entry.getKey())).append("\":[");
                int sIdx = 0;
                for (String sz : entry.getValue()) {
                    if (sIdx > 0) sb.append(",");
                    sb.append("\"").append(escapeJson(sz)).append("\"");
                    sIdx++;
                }
                sb.append("]");
                outfitIdx++;
            }
            sb.append("}");
            sb.append("}");
            out.println(sb.toString());
            return;
        }

        // 3. Admin View: All Bookings (PROTECTED: Admin Role Only)
        if ("all".equalsIgnoreCase(action)) {
            HttpSession session = request.getSession(false);
            String role = (session != null) ? (String) session.getAttribute("userRole") : null;
            if (role == null || !"admin".equalsIgnoreCase(role)) {
                // Not authenticated as Admin -> Redirect to Auth Login with alert
                response.sendRedirect("auth.html?error=admin_only&redirect=rental?action=all");
                return;
            }
            renderAllBookings(response, request);
            return;
        }

        // 4. User View: My Bookings
        if ("my_bookings".equalsIgnoreCase(action)) {
            renderMyBookings(response, request);
            return;
        }

        // 5. Direct PDF Invoice Download (Attachment)
        if ("download_invoice".equalsIgnoreCase(action) || "download_pdf".equalsIgnoreCase(action)) {
            String bookingId = request.getParameter("booking_id");
            if (bookingId == null || bookingId.trim().isEmpty()) {
                bookingId = query;
            }
            if (bookingId != null && !bookingId.trim().isEmpty()) {
                RentalRecord rec = DB.getRentalById(bookingId.trim());
                if (rec != null) {
                    streamInvoicePdf(response, rec, true);
                    return;
                }
            }
            sendErrorResponse(response, "Invoice not found for booking ID: " + escape(bookingId));
            return;
        }

        // 6. View PDF Invoice in Browser (Inline)
        if ("view_pdf".equalsIgnoreCase(action) || "invoice".equalsIgnoreCase(action) || "pdf".equalsIgnoreCase(action)) {
            String bookingId = request.getParameter("booking_id");
            if (bookingId == null || bookingId.trim().isEmpty()) {
                bookingId = query;
            }
            if (bookingId != null && !bookingId.trim().isEmpty()) {
                RentalRecord rec = DB.getRentalById(bookingId.trim());
                if (rec != null) {
                    streamInvoicePdf(response, rec, false);
                    return;
                }
            }
            sendErrorResponse(response, "Invoice not found for booking ID: " + escape(bookingId));
            return;
        }

        // 7. Query Search
        if (query == null || query.trim().isEmpty()) {
            response.sendRedirect("rent.html");
            return;
        }

        renderSearchQuery(response, query.trim());
    }

    private void streamInvoicePdf(HttpServletResponse response, RentalRecord rec, boolean isDownload) throws IOException {
        byte[] pdfBytes = InvoicePdfGenerator.generate(rec);
        response.setContentType("application/pdf");
        String disposition = isDownload ? "attachment" : "inline";
        response.setHeader("Content-Disposition", disposition + "; filename=\"RentAndWear_Invoice_" + rec.bookingId + ".pdf\"");
        response.setContentLength(pdfBytes.length);
        response.getOutputStream().write(pdfBytes);
        response.getOutputStream().flush();
    }

    private void handleSessionInfoJson(HttpServletRequest request, HttpServletResponse response)
            throws IOException {
        response.setContentType("application/json;charset=UTF-8");
        PrintWriter out = response.getWriter();
        HttpSession session = request.getSession(false);

        if (session == null || session.getAttribute("username") == null) {
            out.println("{\"authenticated\":false,\"role\":\"guest\"}");
            return;
        }

        String username = (String) session.getAttribute("username");
        String role = (String) session.getAttribute("userRole");

        // Fetch authoritative profile info from SQLite DB
        DB.User dbUser = DB.getUserByUsername(username);
        String name = (dbUser != null && dbUser.fullName != null && !dbUser.fullName.isEmpty()) 
                      ? dbUser.fullName : (String) session.getAttribute("userName");
        String email = (dbUser != null && dbUser.email != null && !dbUser.email.isEmpty()) 
                       ? dbUser.email : (String) session.getAttribute("userEmail");
        String mobile = (dbUser != null && dbUser.mobile != null && !dbUser.mobile.isEmpty()) 
                        ? dbUser.mobile : (String) session.getAttribute("userMobile");
        String address = (dbUser != null && dbUser.address != null && !dbUser.address.isEmpty()) 
                         ? dbUser.address : (String) session.getAttribute("userAddress");

        out.println("{" +
            "\"authenticated\":true," +
            "\"username\":\"" + escapeJson(username) + "\"," +
            "\"role\":\"" + escapeJson(role != null ? role : "user") + "\"," +
            "\"fullName\":\"" + escapeJson(name != null ? name : username) + "\"," +
            "\"email\":\"" + escapeJson(email != null ? email : "") + "\"," +
            "\"mobile\":\"" + escapeJson(mobile != null ? mobile : "") + "\"," +
            "\"address\":\"" + escapeJson(address != null ? address : "") + "\"" +
        "}");
    }

    private void renderAllBookings(HttpServletResponse response, HttpServletRequest request) throws IOException {
        response.setContentType("text/html;charset=UTF-8");
        PrintWriter out = response.getWriter();

        HttpSession session = request.getSession(false);
        String currentAdmin = (session != null) ? (String) session.getAttribute("username") : "Admin";

        List<RentalRecord> allRentals = DB.getAllRentals();

        int totalBookings = allRentals.size();
        int totalRevenue = 0;
        int totalDeposits = 0;
        int totalDays = 0;
        for (RentalRecord r : allRentals) {
            totalRevenue += r.totalPrice;
            totalDeposits += r.deposit;
            totalDays += r.rentalDays;
        }
        int avgBooking = totalBookings > 0 ? (totalRevenue / totalBookings) : 0;
        double avgDays = totalBookings > 0 ? ((double) totalDays / totalBookings) : 0.0;

        String catParam = request.getParameter("category");
        List<RentalRecord> displayList = new ArrayList<>();
        for (RentalRecord r : allRentals) {
            if (catParam == null || catParam.trim().isEmpty() || "all".equalsIgnoreCase(catParam)) {
                displayList.add(r);
            } else if (r.clothingType.toLowerCase().contains(catParam.toLowerCase().trim())) {
                displayList.add(r);
            }
        }

        out.println("<!DOCTYPE html><html><head><title>Admin Panel - All Bookings</title><link rel='stylesheet' href='style.css'></head><body>");
        out.println("<header><a href='index.html' class='logo'>Rent <span>& Wear</span></a>");
        out.println("<nav><a href='index.html'>Home</a><a href='clothing.html'>Collection</a><a href='rental?action=all' style='color:#93593b; font-weight:bold;'>Admin: All Bookings</a></nav>");
        out.println("<div style='display:flex; align-items:center; gap:10px;'><span class='badge' style='background:#542b2b; color:white;'>🛡️ Admin: " + escape(currentAdmin) + "</span><a href='rental?action=logout' class='button outline' style='padding:6px 14px; font-size:13px;'>Sign Out</a></div></header>");

        out.println("<div class='admin-wrapper'>");
        out.println("  <div class='admin-header-row'>");
        out.println("    <div>");
        out.println("      <p class='cursive admin-eyebrow'>Store Management</p>");
        out.println("      <h1 class='admin-title'>ALL RESERVATIONS OVERVIEW</h1>");
        out.println("    </div>");
        out.println("    <div class='admin-live-badge'><span class='live-indicator'></span> System Active</div>");
        out.println("  </div>");

        // Metrics Grid
        out.println("  <div class='metrics-grid'>");
        out.println("    <div class='metric-card'><span class='metric-icon'>📋</span><h3 class='metric-num'>" + totalBookings + "</h3><p class='metric-lbl'>Total Reservations</p></div>");
        out.println("    <div class='metric-card'><span class='metric-icon'>💰</span><h3 class='metric-num revenue'>₹" + totalRevenue + "</h3><p class='metric-lbl'>Total Revenue</p></div>");
        out.println("    <div class='metric-card'><span class='metric-icon'>📊</span><h3 class='metric-num'>₹" + avgBooking + "</h3><p class='metric-lbl'>Avg Order Value</p></div>");
        out.println("    <div class='metric-card'><span class='metric-icon'>⏱️</span><h3 class='metric-num'>" + String.format("%.1f", avgDays) + " days</h3><p class='metric-lbl'>Avg Duration</p></div>");
        out.println("    <div class='metric-card'><span class='metric-icon'>🛡️</span><h3 class='metric-num'>₹" + totalDeposits + "</h3><p class='metric-lbl'>Deposits Held</p></div>");
        out.println("  </div>");

        // Filter Controls Bar
        String isAllActive = (catParam == null || "all".equalsIgnoreCase(catParam)) ? " active" : "";
        String isDressActive = "Dress".equalsIgnoreCase(catParam) ? " active" : "";
        String isSareeActive = "Saree".equalsIgnoreCase(catParam) ? " active" : "";
        String isSuitActive = "Suit".equalsIgnoreCase(catParam) ? " active" : "";
        String isSherwaniActive = "Sherwani".equalsIgnoreCase(catParam) ? " active" : "";

        out.println("  <div class='admin-filters-bar'>");
        out.println("    <div class='filter-pills-group'>");
        out.println("      <span class='filter-label'>Filter:</span>");
        out.println("      <a href='rental?action=all' class='filter-pill" + isAllActive + "'>All (" + totalBookings + ")</a>");
        out.println("      <a href='rental?action=all&category=Dress' class='filter-pill" + isDressActive + "'>Dresses</a>");
        out.println("      <a href='rental?action=all&category=Saree' class='filter-pill" + isSareeActive + "'>Sarees</a>");
        out.println("      <a href='rental?action=all&category=Suit' class='filter-pill" + isSuitActive + "'>Suits</a>");
        out.println("      <a href='rental?action=all&category=Sherwani' class='filter-pill" + isSherwaniActive + "'>Sherwanis</a>");
        out.println("    </div>");
        out.println("    <div class='filter-counter'>Showing <strong>" + displayList.size() + "</strong> of <strong>" + totalBookings + "</strong> reservations</div>");
        out.println("  </div>");

        out.println("  <div class='admin-table-card'>");
        out.println("    <div class='admin-table-scroll'>");
        out.println("      <table class='admin-table'>");
        out.println("        <thead><tr>");
        out.println("          <th>Booking ID</th><th>Account</th><th>Customer</th><th>Phone</th><th>Outfit</th><th>Size</th><th>Dates</th><th style='text-align:center;'>Days</th><th>Total</th><th>Status</th><th style='text-align:right;'>Invoice Action</th>");
        out.println("        </tr></thead><tbody>");

        if (displayList.isEmpty()) {
            out.println("        <tr><td colspan='11' style='text-align: center; padding: 35px; color: #736762;'>No reservations found matching the selected filter.</td></tr>");
        } else {
            for (RentalRecord b : displayList) {
                out.println("        <tr>"
                    + "<td><span class='booking-id-tag'>" + escape(b.bookingId) + "</span></td>"
                    + "<td><span class='account-badge'>@" + escape(b.username != null ? b.username : "guest") + "</span></td>"
                    + "<td><strong>" + escape(b.customerName) + "</strong></td>"
                    + "<td><span style='white-space:nowrap; font-size:13px; color:#555;'>" + escape(b.mobile) + "</span></td>"
                    + "<td><span class='outfit-title'>" + escape(b.clothingType) + "</span></td>"
                    + "<td><span class='size-pill'>" + escape(b.size) + "</span></td>"
                    + "<td><span class='dates-range'>" + escape(b.startDate) + " <span class='range-arrow'>→</span> " + escape(b.returnDate) + "</span></td>"
                    + "<td style='text-align:center;'><span class='days-badge'>" + b.rentalDays + "d</span></td>"
                    + "<td><span class='total-tag'>₹" + b.totalPrice + "</span></td>"
                    + "<td><span class='status-pill status-confirmed'><span class='status-dot'></span>" + escape(b.status) + "</span></td>"
                    + "<td style='text-align:right;'>"
                    + "  <div class='invoice-action-pill-group'>"
                    + "    <a href='rental?action=download_invoice&booking_id=" + escape(b.bookingId) + "' class='pdf-download-btn' title='Direct Download PDF Invoice'>"
                    + "      <svg width='13' height='13' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/><polyline points='7 10 12 15 17 10'/><line x1='12' y1='15' x2='12' y2='3'/></svg>"
                    + "      <span>Download PDF</span>"
                    + "    </a>"
                    + "    <a href='rental?action=view_pdf&booking_id=" + escape(b.bookingId) + "' target='_blank' class='pdf-preview-btn' title='Open & Preview PDF in browser'>"
                    + "      <svg width='13' height='13' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z'/><circle cx='12' cy='12' r='3'/></svg>"
                    + "    </a>"
                    + "  </div>"
                    + "</td>"
                    + "</tr>");
            }
        }
        out.println("        </tbody></table></div></div>");
        out.println("  <div class='actions-bar' style='margin-top: 25px;'><a href='index.html' class='button outline'>Back to Home</a><a href='auth.html' class='button outline'>Switch Account</a></div>");
        out.println("</div>");
        out.println("<footer><p>© 2026 Rent & Wear</p></footer></body></html>");
    }

    private void renderMyBookings(HttpServletResponse response, HttpServletRequest request) throws IOException {
        response.setContentType("text/html;charset=UTF-8");
        PrintWriter out = response.getWriter();

        HttpSession session = request.getSession(false);
        String username = (session != null) ? (String) session.getAttribute("username") : null;
        if (username == null) {
            response.sendRedirect("auth.html?redirect=rental?action=my_bookings");
            return;
        }

        List<RentalRecord> myList = DB.getRentalsForUser(username);

        out.println("<!DOCTYPE html><html><head><title>My Bookings - Rent & Wear</title><link rel='stylesheet' href='style.css'></head><body>");
        out.println("<header><a href='index.html' class='logo'>Rent <span>& Wear</span></a><nav><a href='index.html'>Home</a><a href='clothing.html'>Collection</a><a href='rent.html'>Rent Now</a><a href='rental?action=my_bookings' style='color:#93593b; font-weight:bold;'>My Bookings</a></nav><a href='rent.html' class='nav-button'>Book an Outfit</a></header>");
        out.println("<div style='max-width: 900px; margin: 40px auto; padding: 20px;'>");
        out.println("<p class='cursive' style='margin: 0; font-size: 22px;'>Customer Portal</p>");
        out.println("<h1>MY RENTAL RESERVATIONS</h1>");
        out.println("<p style='color: #736762;'>Showing your past and active outfit reservations for account: <strong>" + escape(username) + "</strong></p>");

        String justBookedId = request.getParameter("booking_id");
        if ("true".equalsIgnoreCase(request.getParameter("booked")) && justBookedId != null) {
            out.println("<div class='booking-success-banner'>");
            out.println("  <div class='success-banner-badge'>✓ RESERVATION CONFIRMED</div>");
            out.println("  <h2 class='success-banner-title'>Your Outfit Has Been Successfully Booked!</h2>");
            out.println("  <p class='success-banner-text'>Booking Reference <strong>" + escape(justBookedId) + "</strong> is secured. Your direct PDF tax invoice is ready for download below.</p>");
            out.println("  <div style='margin-top: 14px;'>");
            out.println("    <a href='rental?action=download_invoice&booking_id=" + escape(justBookedId) + "' class='pdf-download-btn' style='padding: 9px 18px; font-size: 13px;'><svg width='14' height='14' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/><polyline points='7 10 12 15 17 10'/><line x1='12' y1='15' x2='12' y2='3'/></svg><span>Download Official PDF Invoice</span></a>");
            out.println("  </div>");
            out.println("</div>");
        }

        if (myList.isEmpty()) {
            out.println("<div class='estimate-box' style='padding:30px; text-align:center;'>");
            out.println("<h3>You haven't made any reservations yet!</h3>");
            out.println("<p>Explore our exclusive collection and rent an outfit for your next special event.</p>");
            out.println("<a href='clothing.html' class='button' style='margin-top:15px;'>Browse Catalog</a>");
            out.println("</div>");
        } else {
            for (RentalRecord b : myList) {
                out.println("<div class='estimate-box' style='margin-bottom: 20px; text-align: left;'>");
                out.println("    <div style='display: flex; justify-content: space-between; align-items: center;'>");
                out.println("        <h3 style='margin: 0; color: #542b2b;'>" + escape(b.clothingType) + " (" + escape(b.size) + ")</h3>");
                out.println("        <span class='badge badge-success'>" + escape(b.status) + "</span>");
                out.println("    </div>");
                out.println("    <hr class='estimate-divider'>");
                out.println("    <div class='estimate-row'><span>Booking ID:</span><strong>" + escape(b.bookingId) + "</strong></div>");
                out.println("    <div class='estimate-row'><span>Reserved Dates:</span><span>" + escape(b.startDate) + " to " + escape(b.returnDate) + " (" + b.rentalDays + " days)</span></div>");
                out.println("    <div class='estimate-row total-row'><span>Total Paid:</span><strong class='price'>₹" + b.totalPrice + "</strong></div>");
                out.println("    <div style='margin-top: 15px; display: flex; gap: 10px; align-items: center; flex-wrap: wrap;'>");
                out.println("        <a href='rental?action=download_invoice&booking_id=" + escape(b.bookingId) + "' class='pdf-download-btn' title='Direct Download PDF Invoice'><svg width='13' height='13' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/><polyline points='7 10 12 15 17 10'/><line x1='12' y1='15' x2='12' y2='3'/></svg><span>Download PDF Invoice</span></a>");
                out.println("        <a href='rental?action=view_pdf&booking_id=" + escape(b.bookingId) + "' target='_blank' class='pdf-preview-btn-full' title='Open & Preview PDF'><svg width='13' height='13' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z'/><circle cx='12' cy='12' r='3'/></svg><span>Preview PDF</span></a>");
                out.println("    </div>");
                out.println("</div>");
            }
        }

        out.println("<div class='actions-bar' style='margin-top:25px;'><a href='rent.html' class='button'>Rent Another Outfit</a><a href='index.html' class='button outline'>Back to Home</a></div>");
        out.println("</div><footer><p>© 2026 Rent & Wear</p></footer></body></html>");
    }

    private void renderSearchQuery(HttpServletResponse response, String cleanQuery) throws IOException {
        response.setContentType("text/html;charset=UTF-8");
        PrintWriter out = response.getWriter();

        List<RentalRecord> matches = DB.searchRentals(cleanQuery);

        out.println("<!DOCTYPE html><html><head><title>Booking Status - Rent & Wear</title><link rel='stylesheet' href='style.css'></head><body>");
        out.println("<header><a href='index.html' class='logo'>Rent <span>& Wear</span></a><nav><a href='index.html'>Home</a><a href='clothing.html'>Clothing Collection</a><a href='rent.html'>Rent Now</a></nav><a href='rent.html' class='nav-button'>Book an Outfit</a></header>");
        out.println("<div class='invoice-wrapper' style='max-width: 700px;'>");
        out.println("    <p class='cursive' style='margin: 0; font-size: 20px;'>Reservation Lookup</p><h1 style='margin: 5px 0 20px;'>BOOKING INQUIRY RESULTS</h1>");

        if (matches.isEmpty()) {
            out.println("    <div class='error-box' style='margin: 30px 0;'><h3>No Records Found</h3><p>We could not find any active booking matching '<strong>" + escape(cleanQuery) + "</strong>' in our database.</p></div>");
        } else {
            out.println("    <p style='color: #736762;'>Found <strong>" + matches.size() + "</strong> booking(s):</p>");
            for (RentalRecord item : matches) {
                out.println("    <div class='estimate-box' style='margin-bottom: 20px; text-align: left;'>");
                out.println("        <div style='display: flex; justify-content: space-between; align-items: center;'><h3 style='margin: 0; color: #542b2b;'>" + escape(item.clothingType) + " (" + escape(item.size) + ")</h3><span class='badge badge-success'>" + escape(item.status) + "</span></div>");
                out.println("        <hr class='estimate-divider'>");
                out.println("        <div class='estimate-row'><span>Booking ID:</span><strong>" + escape(item.bookingId) + "</strong></div>");
                out.println("        <div class='estimate-row'><span>Customer:</span><span>" + escape(item.customerName) + "</span></div>");
                out.println("        <div class='estimate-row'><span>Mobile:</span><span>" + escape(item.mobile) + "</span></div>");
                out.println("        <div class='estimate-row'><span>Dates:</span><span>" + escape(item.startDate) + " to " + escape(item.returnDate) + " (" + item.rentalDays + " days)</span></div>");
                out.println("        <div class='estimate-row total-row'><span>Total Paid:</span><strong class='price'>₹" + item.totalPrice + "</strong></div>");
                out.println("        <div style='margin-top: 15px; display: flex; gap: 10px; align-items: center; flex-wrap: wrap;'>");
                out.println("            <a href='rental?action=download_invoice&booking_id=" + escape(item.bookingId) + "' class='pdf-download-btn' title='Direct Download PDF Invoice'><svg width='13' height='13' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4'/><polyline points='7 10 12 15 17 10'/><line x1='12' y1='15' x2='12' y2='3'/></svg><span>Download PDF Invoice</span></a>");
                out.println("            <a href='rental?action=view_pdf&booking_id=" + escape(item.bookingId) + "' target='_blank' class='pdf-preview-btn-full' title='Open & Preview PDF'><svg width='13' height='13' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'><path d='M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z'/><circle cx='12' cy='12' r='3'/></svg><span>Preview PDF</span></a>");
                out.println("        </div>");
                out.println("    </div>");
            }
        }

        out.println("    <div class='actions-bar'><a href='rent.html' class='button'>Look Up Another / Book Outfit</a><a href='index.html' class='button outline'>Back to Home</a></div>");
        out.println("</div><footer><p>© 2026 Rent & Wear</p></footer></body></html>");
    }

    private void sendErrorResponse(HttpServletResponse response, String message) throws IOException {
        response.setContentType("text/html;charset=UTF-8");
        PrintWriter out = response.getWriter();
        out.println("<!DOCTYPE html><html><head><title>Error</title><link rel='stylesheet' href='style.css'></head><body>");
        out.println("<div class='invoice-wrapper' style='max-width: 600px; margin-top: 60px;'>");
        out.println("<h1 style='color: #9b1c1c;'>Error</h1>");
        out.println("<p style='font-size:16px;'>" + escape(message) + "</p>");
        out.println("<div class='actions-bar'><a href='javascript:history.back()' class='button'>← Go Back</a><a href='auth.html' class='button outline'>Go to Login</a></div></div></body></html>");
    }

    private String escape(String text) {
        if (text == null) return "";
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;");
    }

    private String escapeJson(String text) {
        if (text == null) return "";
        return text.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "");
    }

    public static class RentalRecord {
        public String bookingId, username, customerName, email, mobile, address, clothingType, size, startDate, returnDate, status;
        public int rentalDays, dailyRate, rentSubtotal, deposit, totalPrice;

        public RentalRecord(String bookingId, String customerName, String email, String mobile,
                            String address, String clothingType, String size, String startDate,
                            String returnDate, int rentalDays, int dailyRate, int rentSubtotal,
                            int deposit, int totalPrice, String status) {
            this.bookingId = bookingId;
            this.customerName = customerName;
            this.email = email;
            this.mobile = mobile;
            this.address = address;
            this.clothingType = clothingType;
            this.size = size;
            this.startDate = startDate;
            this.returnDate = returnDate;
            this.rentalDays = rentalDays;
            this.dailyRate = dailyRate;
            this.rentSubtotal = rentSubtotal;
            this.deposit = deposit;
            this.totalPrice = totalPrice;
            this.status = status;
        }
    }
}
