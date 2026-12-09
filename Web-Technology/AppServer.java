import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpHandler;
import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.*;
import javax.servlet.*;
import javax.servlet.http.*;

/**
 * AppServer - Standalone Java Web Server for Rent & Wear
 * Runs the Java RentalServlet directly without needing an external Tomcat installation!
 * Usage:
 *   javac -cp .:servlet-api.jar *.java
 *   java -cp .:servlet-api.jar AppServer
 */
public class AppServer {

    private static final int PORT = 8080;
    private static final RentalServlet servlet = new RentalServlet();

    public static void main(String[] args) throws Exception {
        HttpServer server = HttpServer.create(new InetSocketAddress(PORT), 0);

        // 1. Map Java Servlet routes (/rental, /RentalServlet)
        server.createContext("/rental", new ServletHandler());
        server.createContext("/RentalServlet", new ServletHandler());

        // 2. Map static asset file server
        server.createContext("/", new StaticFileHandler());

        server.setExecutor(null); // default executor
        server.start();

        System.out.println("=================================================================");
        System.out.println(" Java Web Server Running on: http://localhost:" + PORT);
        System.out.println(" Processing requests using: RentalServlet.java (HttpServlet)");
        System.out.println("=================================================================");
        System.out.println(" • Home Page:        http://localhost:" + PORT + "/index.html");
        System.out.println(" • Clothing Catalog: http://localhost:" + PORT + "/clothing.html");
        System.out.println(" • Rental Form:      http://localhost:" + PORT + "/rent.html");
        System.out.println(" • All Bookings:     http://localhost:" + PORT + "/rental?action=all");
        System.out.println("=================================================================");
    }

    private static final Map<String, SessionState> SESSIONS = new java.util.concurrent.ConcurrentHashMap<>();

    // Handler that adapts standard Java HttpServer to HttpServlet
    static class ServletHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            String method = exchange.getRequestMethod();
            Map<String, String> params = new HashMap<>();

            // Parse GET query string
            String query = exchange.getRequestURI().getRawQuery();
            if (query != null) {
                parseQuery(query, params);
            }

            // Parse POST body
            if ("POST".equalsIgnoreCase(method)) {
                InputStream is = exchange.getRequestBody();
                ByteArrayOutputStream baos = new ByteArrayOutputStream();
                byte[] buf = new byte[1024];
                int len;
                while ((len = is.read(buf)) != -1) {
                    baos.write(buf, 0, len);
                }
                String body = baos.toString(StandardCharsets.UTF_8.name());
                parseQuery(body, params);
            }

            ByteArrayOutputStream responseBuffer = new ByteArrayOutputStream();
            PrintWriter responseWriter = new PrintWriter(new OutputStreamWriter(responseBuffer, StandardCharsets.UTF_8), true);
            ServletOutputStream servletOutputStream = new ServletOutputStream() {
                @Override
                public void write(int b) throws IOException {
                    responseBuffer.write(b);
                }
                @Override
                public void write(byte[] b, int off, int len) throws IOException {
                    responseBuffer.write(b, off, len);
                }
                @Override
                public boolean isReady() {
                    return true;
                }
                @Override
                public void setWriteListener(javax.servlet.WriteListener writeListener) {
                }
            };

            // Parse incoming cookie for Session management
            String cookieHeader = exchange.getRequestHeaders().getFirst("Cookie");
            String existingSessionId = parseCookie(cookieHeader, "JSESSIONID");
            SessionState currentSession = null;
            if (existingSessionId != null) {
                currentSession = SESSIONS.get(existingSessionId);
            }
            final SessionState[] requestSession = new SessionState[]{ currentSession };
            final String[] newCookieToSet = new String[]{ null };
            final String[] responseContentType = new String[]{ "text/html; charset=UTF-8" };
            final String[] redirectUrl = new String[]{ null };
            final Map<String, String> responseCustomHeaders = new HashMap<>();

            // Mock HttpServletRequest & HttpServletResponse for the Servlet
            HttpServletRequest req = createMockRequest(method, exchange.getRequestURI().getPath(), params, requestSession, newCookieToSet);
            HttpServletResponse res = createMockResponse(responseWriter, servletOutputStream, responseContentType, redirectUrl, responseCustomHeaders);

            try {
                servlet.service(req, res);
            } catch (Exception e) {
                e.printStackTrace();
            }

            responseWriter.flush();
            byte[] responseBytes = responseBuffer.toByteArray();

            // Set session cookies if updated
            if (newCookieToSet[0] != null) {
                exchange.getResponseHeaders().set("Set-Cookie", newCookieToSet[0]);
            } else if (requestSession[0] != null && !requestSession[0].valid) {
                exchange.getResponseHeaders().set("Set-Cookie", "JSESSIONID=; Path=/; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Max-Age=0");
            }

            for (Map.Entry<String, String> entry : responseCustomHeaders.entrySet()) {
                exchange.getResponseHeaders().set(entry.getKey(), entry.getValue());
            }

            if (redirectUrl[0] != null) {
                exchange.getResponseHeaders().set("Location", redirectUrl[0]);
                exchange.sendResponseHeaders(302, responseBytes.length);
            } else {
                exchange.getResponseHeaders().set("Content-Type", responseContentType[0]);
                exchange.sendResponseHeaders(200, responseBytes.length);
            }

            OutputStream os = exchange.getResponseBody();
            os.write(responseBytes);
            os.close();
        }

        private static String parseCookie(String header, String cookieName) {
            if (header == null) return null;
            String[] parts = header.split(";");
            for (String part : parts) {
                String trimmed = part.trim();
                if (trimmed.startsWith(cookieName + "=")) {
                    return trimmed.substring(cookieName.length() + 1).trim();
                }
            }
            return null;
        }

        private static void parseQuery(String query, Map<String, String> params) {
            String[] pairs = query.split("&");
            for (String pair : pairs) {
                int idx = pair.indexOf("=");
                try {
                    if (idx > 0) {
                        String key = URLDecoder.decode(pair.substring(0, idx), "UTF-8");
                        String val = URLDecoder.decode(pair.substring(idx + 1), "UTF-8");
                        params.put(key, val);
                    } else if (idx < 0 && !pair.isEmpty()) {
                        params.put(URLDecoder.decode(pair, "UTF-8"), "");
                    }
                } catch (Exception ignored) {}
            }
        }
    }

    // Static File Server for HTML, CSS, JS, JPG
    static class StaticFileHandler implements HttpHandler {
        @Override
        public void handle(HttpExchange exchange) throws IOException {
            String path = exchange.getRequestURI().getPath();
            if ("/".equals(path) || path.isEmpty()) {
                path = "/index.html";
            }

            File file = new File("." + path);
            if (!file.exists() || file.isDirectory()) {
                String notFound = "<h1>404 Not Found</h1>";
                exchange.sendResponseHeaders(404, notFound.length());
                OutputStream os = exchange.getResponseBody();
                os.write(notFound.getBytes());
                os.close();
                return;
            }

            String mime = "application/octet-stream";
            String lower = path.toLowerCase();
            if (lower.endsWith(".html")) mime = "text/html; charset=UTF-8";
            else if (lower.endsWith(".css")) mime = "text/css";
            else if (lower.endsWith(".js")) mime = "application/javascript";
            else if (lower.endsWith(".jpg") || lower.endsWith(".jpeg")) mime = "image/jpeg";
            else if (lower.endsWith(".png")) mime = "image/png";

            exchange.getResponseHeaders().set("Content-Type", mime);
            byte[] bytes = Files.readAllBytes(file.toPath());
            exchange.sendResponseHeaders(200, bytes.length);
            OutputStream os = exchange.getResponseBody();
            os.write(bytes);
            os.close();
        }
    }

    // Session state model
    static class SessionState {
        final String id;
        final long creationTime = System.currentTimeMillis();
        long lastAccessedTime = System.currentTimeMillis();
        final Map<String, Object> attributes = new java.util.concurrent.ConcurrentHashMap<>();
        volatile boolean valid = true;

        SessionState(String id) {
            this.id = id;
        }
    }

    // Lightweight dynamic proxy implementation for HttpSession
    private static HttpSession createMockSession(SessionState state) {
        return (HttpSession) java.lang.reflect.Proxy.newProxyInstance(
            AppServer.class.getClassLoader(),
            new Class<?>[]{HttpSession.class},
            (proxy, m, args) -> {
                String name = m.getName();
                if (!state.valid && !"getId".equals(name)) {
                    throw new IllegalStateException("Session has been invalidated");
                }
                state.lastAccessedTime = System.currentTimeMillis();
                if ("getId".equals(name)) return state.id;
                if ("getAttribute".equals(name)) return state.attributes.get((String) args[0]);
                if ("setAttribute".equals(name)) {
                    if (args[1] == null) state.attributes.remove((String) args[0]);
                    else state.attributes.put((String) args[0], args[1]);
                    return null;
                }
                if ("removeAttribute".equals(name)) {
                    state.attributes.remove((String) args[0]);
                    return null;
                }
                if ("getAttributeNames".equals(name)) return Collections.enumeration(state.attributes.keySet());
                if ("getCreationTime".equals(name)) return state.creationTime;
                if ("getLastAccessedTime".equals(name)) return state.lastAccessedTime;
                if ("invalidate".equals(name)) {
                    state.valid = false;
                    SESSIONS.remove(state.id);
                    return null;
                }
                if ("isNew".equals(name)) return false;
                return null;
            }
        );
    }

    // Lightweight dynamic proxy implementation for HttpServletRequest
    @SuppressWarnings("unchecked")
    private static HttpServletRequest createMockRequest(String method, String path, Map<String, String> params,
                                                        SessionState[] requestSession, String[] newCookieToSet) {
        return (HttpServletRequest) java.lang.reflect.Proxy.newProxyInstance(
            AppServer.class.getClassLoader(),
            new Class<?>[]{HttpServletRequest.class},
            (proxy, m, args) -> {
                String name = m.getName();
                if ("getMethod".equals(name)) return method;
                if ("getRequestURI".equals(name)) return path;
                if ("getParameter".equals(name)) return params.get((String) args[0]);
                if ("getParameterMap".equals(name)) return params;
                if ("setCharacterEncoding".equals(name)) return null;
                if ("getSession".equals(name)) {
                    boolean create = (args == null || args.length == 0) || Boolean.TRUE.equals(args[0]);
                    if (requestSession[0] != null && requestSession[0].valid) {
                        return createMockSession(requestSession[0]);
                    }
                    if (create) {
                        String newId = UUID.randomUUID().toString();
                        SessionState newState = new SessionState(newId);
                        SESSIONS.put(newId, newState);
                        requestSession[0] = newState;
                        newCookieToSet[0] = "JSESSIONID=" + newId + "; Path=/; HttpOnly";
                        return createMockSession(newState);
                    }
                    return null;
                }
                return null;
            }
        );
    }

    // Lightweight dynamic proxy implementation for HttpServletResponse
    @SuppressWarnings("unchecked")
    private static HttpServletResponse createMockResponse(PrintWriter writer, ServletOutputStream outputStream, String[] responseContentType, String[] redirectUrl, Map<String, String> responseHeaders) {
        return (HttpServletResponse) java.lang.reflect.Proxy.newProxyInstance(
            AppServer.class.getClassLoader(),
            new Class<?>[]{HttpServletResponse.class},
            (proxy, m, args) -> {
                String name = m.getName();
                if ("getWriter".equals(name)) return writer;
                if ("getOutputStream".equals(name)) return outputStream;
                if ("flushBuffer".equals(name)) {
                    writer.flush();
                    outputStream.flush();
                    return null;
                }
                if ("setContentType".equals(name)) {
                    responseContentType[0] = (String) args[0];
                    return null;
                }
                if ("setHeader".equals(name) || "addHeader".equals(name)) {
                    if (args[0] != null && args[1] != null) {
                        responseHeaders.put((String) args[0], (String) args[1]);
                    }
                    return null;
                }
                if ("getCharacterEncoding".equals(name)) return "UTF-8";
                if ("setCharacterEncoding".equals(name)) return null;
                if ("containsHeader".equals(name)) return responseHeaders.containsKey((String) args[0]);
                if ("sendRedirect".equals(name)) {
                    redirectUrl[0] = (String) args[0];
                    writer.println("<script>window.location.href='" + args[0] + "';</script>");
                    return null;
                }
                Class<?> ret = m.getReturnType();
                if (ret.equals(boolean.class)) return false;
                if (ret.equals(int.class)) return 0;
                if (ret.equals(long.class)) return 0L;
                return null;
            }
        );
    }
}
