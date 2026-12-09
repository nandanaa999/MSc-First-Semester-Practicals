import java.sql.*;
import java.util.Scanner;

/**
 * DBConsole - Interactive SQL Terminal Prompt for Rent & Wear Database
 * Works on Windows, Mac, and Linux without needing any native tools installed!
 *
 * Usage:
 *   Mac/Linux: java -cp .:sqlite-jdbc.jar DBConsole
 *   Windows:   java -cp .;sqlite-jdbc.jar DBConsole
 */
public class DBConsole {
    public static void main(String[] args) {
        System.out.println("===============================================================");
        System.out.println("   RENT & WEAR - SQL DATABASE INTERACTIVE CONSOLE PROMPT       ");
        System.out.println("===============================================================");
        System.out.println(" Connected to: rent_and_wear.db (SQLite)");
        System.out.println(" Commands:");
        System.out.println("   users       -> View all registered users and roles");
        System.out.println("   rentals     -> View all rental bookings");
        System.out.println("   schema      -> Show table structures");
        System.out.println("   exit / quit -> Exit DB console");
        System.out.println(" Or enter any SQL query directly (e.g. SELECT * FROM users;)");
        System.out.println("===============================================================\n");

        try (Scanner scanner = new Scanner(System.in);
             Connection conn = DB.getConnection()) {
            while (true) {
                System.out.print("rentandwear-db> ");
                if (!scanner.hasNextLine()) break;
                String line = scanner.nextLine().trim();
                if (line.isEmpty()) continue;

                if (line.equalsIgnoreCase("exit") || line.equalsIgnoreCase("quit") || line.equalsIgnoreCase(".exit")) {
                    System.out.println("Exiting DB Console. Goodbye!");
                    break;
                }

                if (line.equalsIgnoreCase("users")) {
                    line = "SELECT id, username, password, role, full_name, email, mobile FROM users";
                } else if (line.equalsIgnoreCase("rentals") || line.equalsIgnoreCase("bookings")) {
                    line = "SELECT booking_id, username, customer_name, clothing_type, size, start_date, return_date, total_price, status FROM rentals";
                } else if (line.equalsIgnoreCase("schema")) {
                    line = "SELECT sql FROM sqlite_master WHERE type='table' AND name IN ('users', 'rentals')";
                }

                executeSql(conn, line);
            }
        } catch (Exception e) {
            System.err.println("Database Error: " + e.getMessage());
        }
    }

    private static void executeSql(Connection conn, String sql) {
        try (Statement stmt = conn.createStatement()) {
            boolean isResultSet = stmt.execute(sql);
            if (isResultSet) {
                try (ResultSet rs = stmt.getResultSet()) {
                    ResultSetMetaData md = rs.getMetaData();
                    int cols = md.getColumnCount();

                    // Print column headers
                    StringBuilder header = new StringBuilder();
                    StringBuilder divider = new StringBuilder();
                    for (int i = 1; i <= cols; i++) {
                        String name = md.getColumnLabel(i);
                        header.append(String.format("%-18s | ", name));
                        divider.append("-------------------+--");
                    }
                    System.out.println(header);
                    System.out.println(divider);

                    int count = 0;
                    while (rs.next()) {
                        count++;
                        StringBuilder row = new StringBuilder();
                        for (int i = 1; i <= cols; i++) {
                            String val = rs.getString(i);
                            if (val == null) val = "NULL";
                            if (val.length() > 16) val = val.substring(0, 13) + "...";
                            row.append(String.format("%-18s | ", val));
                        }
                        System.out.println(row);
                    }
                    System.out.println("(" + count + " row" + (count == 1 ? "" : "s") + " returned)\n");
                }
            } else {
                int updated = stmt.getUpdateCount();
                System.out.println("Query executed successfully. " + updated + " row(s) affected.\n");
            }
        } catch (SQLException e) {
            System.out.println("SQL Error: " + e.getMessage() + "\n");
        }
    }
}
