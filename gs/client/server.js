// シンプルな Node.js サーバ (Python / TypeScript 不使用)
// 静的に index.html を配信します。

const http = require("http");
const fs = require("fs");
const path = require("path");

const host = "127.0.0.1";
const port = 8081;

// --- Hot Reload Mechanism ---
let clients = [];
const broadcastReload = () => {
    console.log("Broadcasting reload...");
    clients.forEach(res => res.write("data: reload\n\n"));
};

// Debounce helper
let timeout;
fs.watch(__dirname, { recursive: true }, (eventType, filename) => {
    if (filename && !filename.includes("tmp") && !filename.includes(".git")) {
        if (timeout) clearTimeout(timeout);
        timeout = setTimeout(() => {
            console.log(`Change detected: ${filename}`);
            broadcastReload();
        }, 100);
    }
});
// ----------------------------

const server = http.createServer((req, res) => {
  // SSE Endpoint for Hot Reload
  if (req.url === "/_hot_reload") {
      res.writeHead(200, {
          "Content-Type": "text/event-stream",
          "Cache-Control": "no-cache",
          "Connection": "keep-alive",
      });
      res.write("\n");
      clients.push(res);
      req.on("close", () => {
          clients = clients.filter(c => c !== res);
      });
      return;
  }

  // ルート(/)アクセスのときだけ index.html を返す
  const urlPath = req.url === "/" ? "/index.html" : req.url;
  const filePath = path.join(__dirname, urlPath);

  // 拡張子から簡易的にContent-Typeを決定
  const ext = path.extname(filePath).toLowerCase();
  const contentTypeMap = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".svg": "image/svg+xml",
    ".wasm": "application/wasm",
  };
  const contentType = contentTypeMap[ext] || "text/plain; charset=utf-8";

  fs.readFile(filePath, (err, data) => {
    if (err) {
      if (err.code === "ENOENT") {
        res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
        res.end("404 Not Found");
      } else {
        res.writeHead(500, { "Content-Type": "text/plain; charset=utf-8" });
        res.end("500 Internal Server Error");
      }
      return;
    }

    res.writeHead(200, { "Content-Type": contentType });

    // Inject Hot Reload Script into HTML
    if (ext === ".html") {
        const script = `
        <script>
        (function() {
            console.log("Hot reload enabled");
            new EventSource("/_hot_reload").onmessage = function() {
                console.log("Reloading...");
                location.reload();
            };
        })();
        </script>
        </body>`;
        const html = data.toString().replace("</body>", script);
        res.end(html);
    } else {
        res.end(data);
    }
  });
});

server.listen(port, host, () => {
  console.log(`Server running at http://${host}:${port}/`);
});