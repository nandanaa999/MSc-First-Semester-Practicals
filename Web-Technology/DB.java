import java.sql.*;
import java.util.*;

/**
 * DB.java - SQLite Database Access Layer for Rent & Wear
 * Supports cross-platform terminal queries via `sqlite3 rent_and_wear.db` (Mac/Windows)
 * as well as Java DBConsole for prompt access anywhere.
 */
public class DB {
    private static final String DB_FILE = "rent_and_wear.db";
    private static final String DB_URL = "jdbc:sqlite:" + DB_FILE;

    static {
        try {
            Class.forName("org.sqlite.JDBC");
            initTables();
        } catch (Exception e) {
            System.err.println("[DB Error] Failed to initialize SQLite Database: " + e.getMessage());
            e.printStackTrace();
        }
    }

    public static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(DB_URL);
    }

    private static synchronized void initTables() {
        try (Connection conn = getConnection(); Statement stmt = conn.createStatement()) {
            // Users table with role-based access control (admin or user)
            stmt.execute(
                "CREATE TABLE IF NOT EXISTS users (" +
                "  id INTEGER PRIMARY KEY AUTOINCREMENT," +
                "  username TEXT UNIQUE NOT NULL," +
                "  password TEXT NOT NULL," +
                "  role TEXT NOT NULL DEFAULT 'user'," +
                "  full_name TEXT NOT NULL," +
                "  email TEXT NOT NULL," +
                "  mobile TEXT NOT NULL," +
                "  address TEXT," +
                "  created_at DATETIME DEFAULT CURRENT_TIMESTAMP" +
                ");"
            );

            // Rentals table
            stmt.execute(
                "CREATE TABLE IF NOT EXISTS rentals (" +
                "  booking_id TEXT PRIMARY KEY," +
                "  username TEXT," +
                "  customer_name TEXT NOT NULL," +
                "  email TEXT NOT NULL," +
                "  mobile TEXT NOT NULL," +
                "  address TEXT," +
                "  clothing_type TEXT NOT NULL," +
                "  size TEXT NOT NULL," +
                "  start_date TEXT NOT NULL," +
                "  return_date TEXT NOT NULL," +
                "  rental_days INTEGER NOT NULL," +
                "  daily_rate INTEGER NOT NULL," +
                "  rent_subtotal INTEGER NOT NULL," +
                "  deposit INTEGER NOT NULL," +
                "  total_price INTEGER NOT NULL," +
                "  status TEXT DEFAULT 'Confirmed'," +
                "  created_at DATETIME DEFAULT CURRENT_TIMESTAMP" +
                ");"
            );

            // Seed default admin account if not exists
            try (PreparedStatement checkAdmin = conn.prepareStatement("SELECT id FROM users WHERE username = ?")) {
                checkAdmin.setString(1, "admin");
                ResultSet rs = checkAdmin.executeQuery();
                if (!rs.next()) {
                    try (PreparedStatement insertAdmin = conn.prepareStatement(
                        "INSERT INTO users (username, password, role, full_name, email, mobile, address) " +
                        "VALUES (?, ?, 'admin', 'Store Administrator', 'admin@rentandwear.com', '9999999999', 'Rent & Wear HQ, Floor 4')")) {
                        insertAdmin.setString(1, "admin");
                        insertAdmin.setString(2, "admin123");
                        insertAdmin.executeUpdate();
                        System.out.println("[DB] Seeded default administrator account: admin / admin123");
                    }
                }
            }

            // Seed default customer account if not exists
            try (PreparedStatement checkUser = conn.prepareStatement("SELECT id FROM users WHERE username = ?")) {
                checkUser.setString(1, "customer1");
                ResultSet rs = checkUser.executeQuery();
                if (!rs.next()) {
                    try (PreparedStatement insertUser = conn.prepareStatement(
                        "INSERT INTO users (username, password, role, full_name, email, mobile, address) " +
                        "VALUES (?, ?, 'user', 'customer1', 'customer1@example.com', '9876543210', '42 Park Street, Indiranagar, Bengaluru')")) {
                        insertUser.setString(1, "customer1");
                        insertUser.setString(2, "pass123");
                        insertUser.executeUpdate();
                        System.out.println("[DB] Seeded default user account: customer1 / pass123");
                    }
                }
            }

            // Ensure customer1 profile and rentals are consistent with username 'customer1'
            try (PreparedStatement fixCustomer = conn.prepareStatement(
                "UPDATE users SET full_name = 'customer1', email = 'customer1@example.com' WHERE username = 'customer1' AND (full_name = 'Aisha Sharma' OR full_name IS NULL OR full_name = '')")) {
                fixCustomer.executeUpdate();
            }
            try (PreparedStatement fixRentals = conn.prepareStatement(
                "UPDATE rentals SET customer_name = 'customer1', email = 'customer1@example.com' WHERE username = 'customer1' AND (customer_name = 'Aisha Sharma' OR customer_name IS NULL)")) {
                fixRentals.executeUpdate();
            }

            // Seed demo booking if table is empty
            try (ResultSet rs = stmt.executeQuery("SELECT COUNT(*) FROM rentals")) {
                if (rs.next() && rs.getInt(1) == 0) {
                    try (PreparedStatement insRental = conn.prepareStatement(
                        "INSERT INTO rentals (booking_id, username, customer_name, email, mobile, address, clothing_type, size, start_date, return_date, rental_days, daily_rate, rent_subtotal, deposit, total_price, status) " +
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")) {
                        insRental.setString(1, "RW-2026-1001");
                        insRental.setString(2, "customer1");
                        insRental.setString(3, "customer1");
                        insRental.setString(4, "customer1@example.com");
                        insRental.setString(5, "9876543210");
                        insRental.setString(6, "42 Park Street, Indiranagar, Bengaluru");
                        insRental.setString(7, "Designer Saree");
                        insRental.setString(8, "Free Size");
                        insRental.setString(9, "2026-10-15");
                        insRental.setString(10, "2026-10-18");
                        insRental.setInt(11, 3);
                        insRental.setInt(12, 1300);
                        insRental.setInt(13, 3900);
                        insRental.setInt(14, 500);
                        insRental.setInt(15, 4400);
                        insRental.setString(16, "Confirmed");
                        insRental.executeUpdate();
                    }
                }
            }
        } catch (SQLException e) {
            System.err.println("[DB Error] Init tables exception: " + e.getMessage());
        }
    }

    // User model
    public static class User {
        public int id;
        public String username;
        public String password;
        public String role;
        public String fullName;
        public String email;
        public String mobile;
        public String address;

        public User(int id, String username, String password, String role, String fullName, String email, String mobile, String address) {
            this.id = id;
            this.username = username;
            this.password = password;
            this.role = role;
            this.fullName = fullName;
            this.email = email;
            this.mobile = mobile;
            this.address = address;
        }

        public boolean isAdmin() {
            return "admin".equalsIgnoreCase(role);
        }
    }

    // Authenticate user
    public static User authenticate(String username, String password) {
        if (username == null || password == null) return null;
        String sql = "SELECT * FROM users WHERE LOWER(username) = LOWER(?) AND password = ?";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, username.trim());
            ps.setString(2, password);
            ResultSet rs = ps.executeQuery();
            if (rs.next()) {
                return mapUser(rs);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return null;
    }

    // Check if username exists
    public static boolean usernameExists(String username) {
        if (username == null) return false;
        String sql = "SELECT id FROM users WHERE LOWER(username) = LOWER(?)";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, username.trim());
            ResultSet rs = ps.executeQuery();
            return rs.next();
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return false;
    }

    // Register user
    public static boolean registerUser(String username, String password, String role, String fullName, String email, String mobile, String address) {
        String safeRole = ("admin".equalsIgnoreCase(role)) ? "admin" : "user";
        String sql = "INSERT INTO users (username, password, role, full_name, email, mobile, address) VALUES (?, ?, ?, ?, ?, ?, ?)";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, username.trim());
            ps.setString(2, password);
            ps.setString(3, safeRole);
            ps.setString(4, fullName.trim());
            ps.setString(5, email != null ? email.trim() : "");
            ps.setString(6, mobile != null ? mobile.trim() : "");
            ps.setString(7, address != null ? address.trim() : "");
            ps.executeUpdate();
            return true;
        } catch (SQLException e) {
            e.printStackTrace();
            return false;
        }
    }

    // Fetch user by username
    public static User getUserByUsername(String username) {
        if (username == null) return null;
        String sql = "SELECT * FROM users WHERE LOWER(username) = LOWER(?)";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, username.trim());
            ResultSet rs = ps.executeQuery();
            if (rs.next()) {
                return mapUser(rs);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return null;
    }

    // Update user profile fields if missing or updating address
    public static void updateUserProfile(String username, String fullName, String email, String mobile, String address) {
        if (username == null) return;
        String sql = "UPDATE users SET " +
                     "full_name = CASE WHEN (full_name IS NULL OR full_name = '' OR full_name = username) AND ? != '' THEN ? ELSE full_name END, " +
                     "email = CASE WHEN (email IS NULL OR email = '') AND ? != '' THEN ? ELSE email END, " +
                     "mobile = CASE WHEN (mobile IS NULL OR mobile = '') AND ? != '' THEN ? ELSE mobile END, " +
                     "address = CASE WHEN ? != '' THEN ? ELSE address END " +
                     "WHERE LOWER(username) = LOWER(?)";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, fullName != null ? fullName.trim() : "");
            ps.setString(2, fullName != null ? fullName.trim() : "");
            ps.setString(3, email != null ? email.trim() : "");
            ps.setString(4, email != null ? email.trim() : "");
            ps.setString(5, mobile != null ? mobile.trim() : "");
            ps.setString(6, mobile != null ? mobile.trim() : "");
            ps.setString(7, address != null ? address.trim() : "");
            ps.setString(8, address != null ? address.trim() : "");
            ps.setString(9, username.trim());
            ps.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    // Save rental booking
    public static boolean saveRental(RentalServlet.RentalRecord r) {
        String sql = "INSERT INTO rentals (booking_id, username, customer_name, email, mobile, address, clothing_type, size, start_date, return_date, rental_days, daily_rate, rent_subtotal, deposit, total_price, status) " +
                     "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, r.bookingId);
            ps.setString(2, r.username != null ? r.username : "");
            ps.setString(3, r.customerName);
            ps.setString(4, r.email);
            ps.setString(5, r.mobile);
            ps.setString(6, r.address);
            ps.setString(7, r.clothingType);
            ps.setString(8, r.size);
            ps.setString(9, r.startDate);
            ps.setString(10, r.returnDate);
            ps.setInt(11, r.rentalDays);
            ps.setInt(12, r.dailyRate);
            ps.setInt(13, r.rentSubtotal);
            ps.setInt(14, r.deposit);
            ps.setInt(15, r.totalPrice);
            ps.setString(16, r.status);
            ps.executeUpdate();
            return true;
        } catch (SQLException e) {
            e.printStackTrace();
            return false;
        }
    }

    // Get all rentals (for Admin)
    public static List<RentalServlet.RentalRecord> getAllRentals() {
        List<RentalServlet.RentalRecord> list = new ArrayList<>();
        String sql = "SELECT * FROM rentals ORDER BY created_at DESC";
        try (Connection conn = getConnection(); Statement stmt = conn.createStatement(); ResultSet rs = stmt.executeQuery(sql)) {
            while (rs.next()) {
                list.add(mapRental(rs));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return list;
    }

    // Get rentals for specific user
    public static List<RentalServlet.RentalRecord> getRentalsForUser(String username) {
        List<RentalServlet.RentalRecord> list = new ArrayList<>();
        String sql = "SELECT * FROM rentals WHERE username = ? ORDER BY created_at DESC";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, username);
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                list.add(mapRental(rs));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return list;
    }

    // Search rentals by ID or mobile
    public static List<RentalServlet.RentalRecord> searchRentals(String query) {
        List<RentalServlet.RentalRecord> list = new ArrayList<>();
        String sql = "SELECT * FROM rentals WHERE booking_id = ? OR mobile = ? ORDER BY created_at DESC";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, query);
            ps.setString(2, query);
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                list.add(mapRental(rs));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return list;
    }

    // Get single rental by booking ID
    public static RentalServlet.RentalRecord getRentalById(String bookingId) {
        String sql = "SELECT * FROM rentals WHERE booking_id = ? LIMIT 1";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, bookingId);
            ResultSet rs = ps.executeQuery();
            if (rs.next()) {
                return mapRental(rs);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return null;
    }

    // Standard size offerings for each clothing type in collection
    public static final Map<String, List<String>> OUTFIT_SIZES = new LinkedHashMap<>();
    static {
        // Dresses
        OUTFIT_SIZES.put("Evening Dress", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Party Dress", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Velvet Cocktail Dress", Arrays.asList("XS", "S", "M", "L"));
        OUTFIT_SIZES.put("Floral Maxi Dress", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Sequined Mermaid Gown", Arrays.asList("XS", "S", "M", "L"));

        // Sarees
        OUTFIT_SIZES.put("Designer Saree", Collections.singletonList("Free Size"));
        OUTFIT_SIZES.put("Silk Saree", Collections.singletonList("Free Size"));
        OUTFIT_SIZES.put("Banarasi Brocade Saree", Collections.singletonList("Free Size"));
        OUTFIT_SIZES.put("Georgette Sequin Saree", Collections.singletonList("Free Size"));
        OUTFIT_SIZES.put("Kanjivaram Temple Saree", Collections.singletonList("Free Size"));

        // Suits
        OUTFIT_SIZES.put("Formal Suit", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Party Suit", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Classic Tuxedo Suit", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Royal Bandhgala Suit", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Double-Breasted Check Suit", Arrays.asList("S", "M", "L", "XL"));

        // Sherwanis
        OUTFIT_SIZES.put("Wedding Sherwani", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Classic Sherwani", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Indo-Western Sherwani", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Royal Embroidered Sherwani", Arrays.asList("S", "M", "L", "XL"));
        OUTFIT_SIZES.put("Pastel Floral Sherwani", Arrays.asList("S", "M", "L", "XL"));
    }

    public static List<String> getValidSizes(String clothingType) {
        if (clothingType == null) return Arrays.asList("S", "M", "L", "XL");
        for (Map.Entry<String, List<String>> entry : OUTFIT_SIZES.entrySet()) {
            if (entry.getKey().equalsIgnoreCase(clothingType.trim())) {
                return entry.getValue();
            }
        }
        return Arrays.asList("S", "M", "L", "XL");
    }

    // Check if a specific outfit in a specific size is already booked/locked
    public static boolean isClothingSizeBooked(String clothingType, String size) {
        if (clothingType == null || clothingType.trim().isEmpty()) return false;
        if (size == null || size.trim().isEmpty()) return false;
        String sql = "SELECT COUNT(*) FROM rentals WHERE LOWER(clothing_type) = LOWER(?) AND LOWER(size) = LOWER(?) AND LOWER(status) = 'confirmed'";
        try (Connection conn = getConnection(); PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, clothingType.trim());
            ps.setString(2, size.trim());
            ResultSet rs = ps.executeQuery();
            if (rs.next()) {
                return rs.getInt(1) > 0;
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return false;
    }

    // Get map of outfit name -> set of booked sizes
    public static Map<String, Set<String>> getBookedOutfitSizes() {
        Map<String, Set<String>> map = new LinkedHashMap<>();
        String sql = "SELECT clothing_type, size FROM rentals WHERE LOWER(status) = 'confirmed'";
        try (Connection conn = getConnection(); Statement stmt = conn.createStatement(); ResultSet rs = stmt.executeQuery(sql)) {
            while (rs.next()) {
                String ct = rs.getString(1);
                String sz = rs.getString(2);
                if (ct != null && !ct.trim().isEmpty() && sz != null && !sz.trim().isEmpty()) {
                    map.computeIfAbsent(ct.trim(), k -> new HashSet<>()).add(sz.trim());
                }
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return map;
    }

    // Check if ALL sizes for an outfit are booked
    public static boolean isClothingFullyBooked(String clothingType) {
        if (clothingType == null || clothingType.trim().isEmpty()) return false;
        List<String> validSizes = getValidSizes(clothingType);
        Map<String, Set<String>> bookedMap = getBookedOutfitSizes();
        Set<String> bookedSizes = new HashSet<>();
        for (Map.Entry<String, Set<String>> e : bookedMap.entrySet()) {
            if (e.getKey().equalsIgnoreCase(clothingType.trim())) {
                for (String s : e.getValue()) {
                    bookedSizes.add(s.trim().toLowerCase());
                }
            }
        }
        for (String s : validSizes) {
            if (!bookedSizes.contains(s.trim().toLowerCase())) {
                return false; // at least one size is still available
            }
        }
        return true;
    }

    // Return list of outfits that are completely booked across all available sizes
    public static Set<String> getFullyBookedClothingTypes() {
        Set<String> fullyBooked = new HashSet<>();
        for (String outfit : OUTFIT_SIZES.keySet()) {
            if (isClothingFullyBooked(outfit)) {
                fullyBooked.add(outfit);
            }
        }
        return fullyBooked;
    }

    // Legacy helper: an outfit is considered booked overall only if all sizes are taken
    public static boolean isClothingBooked(String clothingType) {
        return isClothingFullyBooked(clothingType);
    }

    // Legacy helper: all clothing types with at least one active booking
    public static Set<String> getBookedClothingTypes() {
        return getFullyBookedClothingTypes();
    }

    private static User mapUser(ResultSet rs) throws SQLException {
        return new User(
            rs.getInt("id"),
            rs.getString("username"),
            rs.getString("password"),
            rs.getString("role"),
            rs.getString("full_name"),
            rs.getString("email"),
            rs.getString("mobile"),
            rs.getString("address")
        );
    }

    private static RentalServlet.RentalRecord mapRental(ResultSet rs) throws SQLException {
        RentalServlet.RentalRecord r = new RentalServlet.RentalRecord(
            rs.getString("booking_id"),
            rs.getString("customer_name"),
            rs.getString("email"),
            rs.getString("mobile"),
            rs.getString("address"),
            rs.getString("clothing_type"),
            rs.getString("size"),
            rs.getString("start_date"),
            rs.getString("return_date"),
            rs.getInt("rental_days"),
            rs.getInt("daily_rate"),
            rs.getInt("rent_subtotal"),
            rs.getInt("deposit"),
            rs.getInt("total_price"),
            rs.getString("status")
        );
        r.username = rs.getString("username");
        return r;
    }
}
