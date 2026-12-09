import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * InvoicePdfGenerator - Pure Java PDF 1.4 Generator for Rent & Wear.
 * Generates pixel-perfect, beautifully aligned vector PDF invoices.
 * Adheres strictly to the frontend-design luxury editorial aesthetic.
 */
public class InvoicePdfGenerator {

    public static byte[] generate(RentalServlet.RentalRecord record) {
        if (record == null) return new byte[0];

        try {
            ByteArrayOutputStream streamContent = new ByteArrayOutputStream();
            PrintWriter w = new PrintWriter(new OutputStreamWriter(streamContent, StandardCharsets.ISO_8859_1));

            // Page Dimensions: A4 (595.28 x 841.89 points)

            // 1. Top Decorative Brand Stripes (Burgundy & Rose Gold)
            w.println("0.329 0.169 0.169 rg");
            w.println("0 831.89 595.28 10 re f");
            w.println("0.576 0.349 0.231 rg");
            w.println("0 827.89 595.28 4 re f");

            // 2. Header Brand & Store Details (Left)
            drawText(w, "F4", 22, 0.329f, 0.169f, 0.169f, 45, 785, "RENT & WEAR");
            drawText(w, "F1", 9.5f, 0.576f, 0.349f, 0.231f, 45, 770, "Luxury Designer & Ethnic Wear Rentals");
            drawText(w, "F1", 8, 0.42f, 0.40f, 0.38f, 45, 756, "102 Heritage Arcade, MG Road, Mumbai - 400001 | Tel: +91 98765 43210");
            drawText(w, "F1", 8, 0.42f, 0.40f, 0.38f, 45, 744, "Email: support@rentandwear.com | GSTIN: 27AABCR8899K1Z5");

            // 3. Tax Invoice Meta (Right)
            drawText(w, "F4", 16, 0.329f, 0.169f, 0.169f, 380, 785, "TAX INVOICE");
            drawText(w, "F2", 9, 0.15f, 0.15f, 0.15f, 380, 770, "Invoice No: INV-" + escape(record.bookingId));
            drawText(w, "F1", 9, 0.35f, 0.35f, 0.35f, 380, 756, "Booking Ref: " + escape(record.bookingId));

            // Status Badge (Confirmed / Paid)
            w.println("0.910 0.969 0.933 rg 0.737 0.902 0.796 RG 0.75 w");
            w.println("380 733 115 16 re B");
            drawText(w, "F2", 8, 0.051f, 0.408f, 0.196f, 390, 737.5f, "CONFIRMED / PAID");

            // Decorative Divider Line
            w.println("0.847 0.741 0.737 RG 1 w");
            w.println("45 720 m 550 720 l S");

            // 4. Two Information Cards: Billed Customer & Rental Schedule
            float cardY = 600;
            float cardH = 105;

            // Left Card: Customer Information
            w.println("0.980 0.961 0.949 rg 0.880 0.800 0.780 RG 0.75 w");
            w.println("45 " + cardY + " 245 " + cardH + " re B");
            drawText(w, "F2", 9.5f, 0.329f, 0.169f, 0.169f, 55, 688, "CUSTOMER INFORMATION");
            w.println("0.880 0.800 0.780 RG 0.5 w");
            w.println("55 682 m 275 682 l S");

            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 55, 666, "Customer: " + escape(record.customerName));
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 55, 651, "Account ID: @" + escape(record.username != null ? record.username : "guest"));
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 55, 636, "Phone: " + escape(record.mobile));
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 55, 621, "Email: " + escape(record.email));
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 55, 606, "Delivery: " + escape(truncate(record.address, 33)));

            // Right Card: Rental Schedule
            w.println("0.980 0.961 0.949 rg 0.880 0.800 0.780 RG 0.75 w");
            w.println("305 " + cardY + " 245 " + cardH + " re B");
            drawText(w, "F2", 9.5f, 0.329f, 0.169f, 0.169f, 315, 688, "RENTAL SCHEDULE");
            w.println("0.880 0.800 0.780 RG 0.5 w");
            w.println("315 682 m 535 682 l S");

            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 315, 666, "Outfit: " + escape(record.clothingType));
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 315, 651, "Size Selected: " + escape(record.size));
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 315, 636, "Start Date: " + escape(record.startDate));
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 315, 621, "Return Date: " + escape(record.returnDate));
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 315, 606, "Duration: " + record.rentalDays + " Day(s)");

            // 5. Itemized Table
            float tableY = 560;
            // Table Header Bar (Solid Burgundy)
            w.println("0.329 0.169 0.169 rg");
            w.println("45 " + tableY + " 505 24 re f");

            drawText(w, "F2", 9, 1f, 1f, 1f, 55, tableY + 7, "Item Description");
            drawText(w, "F2", 9, 1f, 1f, 1f, 240, tableY + 7, "Size");
            drawText(w, "F2", 9, 1f, 1f, 1f, 295, tableY + 7, "Duration");
            drawText(w, "F2", 9, 1f, 1f, 1f, 365, tableY + 7, "Rate/Day");
            drawText(w, "F2", 9, 1f, 1f, 1f, 460, tableY + 7, "Amount (INR)");

            // Row 1: Outfit Rental
            float row1Y = tableY - 24;
            drawText(w, "F2", 9, 0.15f, 0.15f, 0.15f, 55, row1Y, escape(record.clothingType));
            drawText(w, "F1", 8.5f, 0.3f, 0.3f, 0.3f, 240, row1Y, escape(record.size));
            drawText(w, "F1", 8.5f, 0.3f, 0.3f, 0.3f, 295, row1Y, record.rentalDays + " days");
            drawText(w, "F1", 8.5f, 0.3f, 0.3f, 0.3f, 365, row1Y, "Rs. " + record.dailyRate);
            drawText(w, "F2", 9, 0.15f, 0.15f, 0.15f, 460, row1Y, "Rs. " + record.rentSubtotal);

            w.println("0.900 0.880 0.870 RG 0.5 w");
            w.println("45 " + (row1Y - 8) + " m 550 " + (row1Y - 8) + " l S");

            // Row 2: Refundable Security Deposit
            float row2Y = row1Y - 24;
            drawText(w, "F1", 8.5f, 0.35f, 0.35f, 0.35f, 55, row2Y, "Refundable Security Deposit [100% Refundable on Return]");
            drawText(w, "F1", 8.5f, 0.6f, 0.6f, 0.6f, 240, row2Y, "-");
            drawText(w, "F1", 8.5f, 0.6f, 0.6f, 0.6f, 295, row2Y, "-");
            drawText(w, "F1", 8.5f, 0.6f, 0.6f, 0.6f, 365, row2Y, "-");
            drawText(w, "F1", 8.5f, 0.25f, 0.25f, 0.25f, 460, row2Y, "Rs. " + record.deposit);

            w.println("0.900 0.880 0.870 RG 0.5 w");
            w.println("45 " + (row2Y - 8) + " m 550 " + (row2Y - 8) + " l S");

            // Row 3: Express Courier & Protective Garment Bag
            float row3Y = row2Y - 24;
            drawText(w, "F1", 8.5f, 0.35f, 0.35f, 0.35f, 55, row3Y, "Sanitized Express Courier & Protective Garment Bag");
            drawText(w, "F1", 8.5f, 0.6f, 0.6f, 0.6f, 240, row3Y, "-");
            drawText(w, "F1", 8.5f, 0.6f, 0.6f, 0.6f, 295, row3Y, "-");
            drawText(w, "F1", 8.5f, 0.6f, 0.6f, 0.6f, 365, row3Y, "-");
            drawText(w, "F2", 8.5f, 0.051f, 0.408f, 0.196f, 430, row3Y, "Complimentary [Rs. 0]");

            // 6. Total Amount Box
            float totalBoxY = row3Y - 32;
            w.println("0.980 0.961 0.949 rg 0.576 0.349 0.231 RG 1 w");
            w.println("45 " + totalBoxY + " 505 28 re B");

            drawText(w, "F2", 10, 0.329f, 0.169f, 0.169f, 290, totalBoxY + 9, "TOTAL PAID / PAYABLE:");
            drawText(w, "F2", 12, 0.576f, 0.349f, 0.231f, 460, totalBoxY + 9, "Rs. " + record.totalPrice);

            // 7. Security Deposit & Fabric Care Guidelines
            float noteY = totalBoxY - 72;
            w.println("0.980 0.961 0.949 rg 0.880 0.800 0.780 RG 0.75 w");
            w.println("45 " + noteY + " 505 58 re B");
            // Burgundy accent bar on the left edge
            w.println("0.576 0.349 0.231 rg");
            w.println("45 " + noteY + " 4 58 re f");

            drawText(w, "F2", 8.5f, 0.329f, 0.169f, 0.169f, 58, noteY + 40, "SECURITY DEPOSIT & FABRIC CARE GUIDELINES");
            drawText(w, "F1", 8, 0.30f, 0.30f, 0.30f, 58, noteY + 25, "- Refundable security deposit of Rs. " + record.deposit + " is credited back within 48 hours of return inspection.");
            drawText(w, "F1", 8, 0.30f, 0.30f, 0.30f, 58, noteY + 12, "- Eco-friendly dry cleaning is covered by Rent & Wear. Please do not wash or iron delicate fabrics.");

            // 8. Footer Section
            w.println("0.847 0.741 0.737 RG 0.5 w");
            w.println("45 75 m 550 75 l S");

            drawText(w, "F1", 8, 0.45f, 0.45f, 0.45f, 110, 60, "Thank you for choosing Rent & Wear. For customer concierge & billing, contact billing@rentandwear.com");
            drawText(w, "F1", 7.5f, 0.55f, 0.55f, 0.55f, 170, 48, "This is an officially verified computer-generated PDF tax invoice.");

            w.flush();
            byte[] contentBytes = streamContent.toByteArray();

            // Assemble PDF 1.4 Object Structure
            ByteArrayOutputStream pdfOut = new ByteArrayOutputStream();
            List<Long> offsets = new ArrayList<>();

            // Header
            write(pdfOut, "%PDF-1.4\n%\u00E2\u00E3\u00CF\u00D3\n");

            // Obj 1: Catalog
            offsets.add((long) pdfOut.size());
            write(pdfOut, "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");

            // Obj 2: Pages
            offsets.add((long) pdfOut.size());
            write(pdfOut, "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");

            // Obj 3: Page
            offsets.add((long) pdfOut.size());
            write(pdfOut, "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /Font << /F1 4 0 R /F2 5 0 R /F3 6 0 R /F4 7 0 R >> >> /Contents 8 0 R >>\nendobj\n");

            // Obj 4: Helvetica
            offsets.add((long) pdfOut.size());
            write(pdfOut, "4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n");

            // Obj 5: Helvetica-Bold
            offsets.add((long) pdfOut.size());
            write(pdfOut, "5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>\nendobj\n");

            // Obj 6: Times-Roman
            offsets.add((long) pdfOut.size());
            write(pdfOut, "6 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>\nendobj\n");

            // Obj 7: Times-Bold
            offsets.add((long) pdfOut.size());
            write(pdfOut, "7 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold >>\nendobj\n");

            // Obj 8: Contents stream
            offsets.add((long) pdfOut.size());
            write(pdfOut, "8 0 obj\n<< /Length " + contentBytes.length + " >>\nstream\n");
            pdfOut.write(contentBytes);
            write(pdfOut, "\nendstream\nendobj\n");

            // XRef Table
            long xrefOffset = pdfOut.size();
            int totalObjs = offsets.size() + 1;
            write(pdfOut, "xref\n0 " + totalObjs + "\n");
            write(pdfOut, "0000000000 65535 f \n");
            for (Long off : offsets) {
                write(pdfOut, String.format(Locale.US, "%010d 00000 n \n", off));
            }

            // Trailer
            write(pdfOut, "trailer\n<< /Size " + totalObjs + " /Root 1 0 R >>\nstartxref\n" + xrefOffset + "\n%%EOF\n");

            return pdfOut.toByteArray();
        } catch (Exception e) {
            e.printStackTrace();
            return new byte[0];
        }
    }

    private static void drawText(PrintWriter w, String fontId, float size, float r, float g, float b, float x, float y, String text) {
        w.println("BT");
        w.println("/" + fontId + " " + size + " Tf");
        w.printf(Locale.US, "%.3f %.3f %.3f rg%n", r, g, b);
        w.printf(Locale.US, "1 0 0 1 %.2f %.2f Tm%n", x, y);
        w.println("(" + escape(text) + ") Tj");
        w.println("ET");
    }

    private static void write(OutputStream os, String s) throws IOException {
        os.write(s.getBytes(StandardCharsets.ISO_8859_1));
    }

    private static String escape(String s) {
        if (s == null) return "";
        return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)");
    }

    private static String truncate(String s, int maxLen) {
        if (s == null) return "";
        if (s.length() <= maxLen) return s;
        return s.substring(0, maxLen - 3) + "...";
    }
}
