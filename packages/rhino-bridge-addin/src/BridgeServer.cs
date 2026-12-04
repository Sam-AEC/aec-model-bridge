using System;
using System.IO;
using System.Net;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using Rhino;

namespace RhinoBridge
{
    public class BridgeServer
    {
        // Per-user token shared with the MCP server: %LOCALAPPDATA%\AECModelBridge\panel-hub.token
        // (MCP_PANEL_TOKEN_FILE overrides), sent as "Authorization: Bearer <token>" like the Revit
        // bridge. Re-read on every request so a hub started later is picked up. Never logged.
        private static readonly System.Text.RegularExpressions.Regex TokenPattern =
            new System.Text.RegularExpressions.Regex("^[A-Za-z0-9_-]{43}$");

        private static string? ReadToken()
        {
            try
            {
                var path = Environment.GetEnvironmentVariable("MCP_PANEL_TOKEN_FILE");
                if (string.IsNullOrEmpty(path))
                    path = System.IO.Path.Combine(
                        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                        "AECModelBridge", "panel-hub.token");
                if (!System.IO.File.Exists(path)) return null;
                var value = System.IO.File.ReadAllText(path, Encoding.ASCII).Trim();
                return TokenPattern.IsMatch(value) ? value : null;
            }
            catch { return null; }
        }

        private static bool TokenMatches(string? presented, string expected)
        {
            if (presented == null) return false;
            var a = Encoding.UTF8.GetBytes(presented);
            var b = Encoding.UTF8.GetBytes(expected);
            var diff = a.Length ^ b.Length;
            for (var i = 0; i < Math.Min(a.Length, b.Length); i++) diff |= a[i] ^ b[i];
            return diff == 0;
        }

        private static bool IsLoopbackOrigin(string? origin)
        {
            if (origin == null) return true;
            if (!Uri.TryCreate(origin, UriKind.Absolute, out var uri)) return false;
            return uri.Host == "127.0.0.1" || uri.Host == "localhost" || uri.Host == "[::1]";
        }

        /// <summary>Null when the request may run; otherwise the status code to refuse with.</summary>
        private static int? Refusal(HttpListenerRequest request)
        {
            if (!IsLoopbackOrigin(request.Headers["Origin"])) return 403;
            if (request.Url?.AbsolutePath == "/health" && request.HttpMethod == "GET") return null;
            var token = ReadToken();
            if (token == null) return 401;
            return TokenMatches(request.Headers["Authorization"], "Bearer " + token) ? (int?)null : 401;
        }
        private readonly HttpListener _listener;
        private CancellationTokenSource _cts = new();
        private Task? _listenerTask;

        public BridgeServer(int port)
        {
            Port = port;
            _listener = new HttpListener();
            _listener.Prefixes.Add($"http://127.0.0.1:{Port}/");
        }

        public int Port { get; private set; }
        public bool IsListening { get; private set; }

        public void Start()
        {
            if (IsListening) return;
            try
            {
                _listener.Start();
                IsListening = true;
                _cts = new CancellationTokenSource();
                _listenerTask = Task.Run(() => ListenLoop(_cts.Token));
            }
            catch (Exception ex)
            {
                RhinoApp.WriteLine($"Failed to start HTTP listener on port {Port}: {ex.Message}");
            }
        }

        public void Stop()
        {
            if (!IsListening) return;
            IsListening = false;
            _cts.Cancel();
            _listener.Stop();
            try { _listenerTask?.Wait(2000); } catch { }
        }

        private async Task ListenLoop(CancellationToken token)
        {
            while (!token.IsCancellationRequested && _listener.IsListening)
            {
                try
                {
                    var context = await _listener.GetContextAsync().ConfigureAwait(false);
                    _ = Task.Run(() => HandleRequestAsync(context), token);
                }
                catch (HttpListenerException) { break; }
                catch (OperationCanceledException) { break; }
                catch (Exception) { /* log error */ }
            }
        }

        private async Task HandleRequestAsync(HttpListenerContext context)
        {
            var request = context.Request;
            var response = context.Response;

            // No CORS headers: browsers may not call this bridge. OPTIONS never runs anything.
            if (request.HttpMethod == "OPTIONS")
            {
                response.StatusCode = IsLoopbackOrigin(request.Headers["Origin"]) ? 204 : 403;
                response.Close();
                return;
            }

            var refusal = Refusal(request);
            if (refusal != null)
            {
                response.StatusCode = refusal.Value;
                response.Close();
                return;
            }

            try
            {
                string resultJson;

                if (request.Url?.AbsolutePath == "/health" && request.HttpMethod == "GET")
                {
                    resultJson = JsonSerializer.Serialize(new { status = "healthy", bridge = "Rhino Bridge Addin", port = Port });
                }
                else if (request.Url?.AbsolutePath == "/execute" && request.HttpMethod == "POST")
                {
                    using var reader = new StreamReader(request.InputStream, request.ContentEncoding ?? Encoding.UTF8);
                    var body = await reader.ReadToEndAsync();

                    var tcs = new TaskCompletionSource<string>();
                    
                    // Execute on Rhino main thread
                    RhinoApp.InvokeOnUiThread((Action)(() =>
                    {
                        try
                        {
                            var result = BridgeCommands.ExecuteCommand(body);
                            tcs.SetResult(result);
                        }
                        catch (Exception ex)
                        {
                            tcs.SetException(ex);
                        }
                    }));

                    resultJson = await tcs.Task;
                }
                else
                {
                    response.StatusCode = 404;
                    resultJson = JsonSerializer.Serialize(new { error = "Not found" });
                }

                var buffer = Encoding.UTF8.GetBytes(resultJson);
                response.ContentType = "application/json";
                response.ContentLength64 = buffer.Length;
                await response.OutputStream.WriteAsync(buffer, 0, buffer.Length);
            }
            catch (Exception ex)
            {
                response.StatusCode = 500;
                var errBuffer = Encoding.UTF8.GetBytes(JsonSerializer.Serialize(new { error = ex.Message }));
                try { await response.OutputStream.WriteAsync(errBuffer, 0, errBuffer.Length); } catch { }
            }
            finally
            {
                response.Close();
            }
        }
    }
}
