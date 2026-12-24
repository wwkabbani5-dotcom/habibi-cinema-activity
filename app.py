<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Habibi Cinema</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      background: #0d0d0d;
      color: #fff;
      font-family: 'Segoe UI', Tahoma, sans-serif;
      height: 100vh;
      overflow: hidden;
    }
    #loading {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100vh;
      gap: 16px;
    }
    .spinner {
      width: 48px; height: 48px;
      border: 4px solid rgba(233,30,99,0.3);
      border-top-color: #e91e63;
      border-radius: 50%;
      animation: spin .8s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    #loading h2 { font-size: 20px; color: #e91e63; }
    #loading p { color: #888; font-size: 14px; }

    #toolbar {
      display: none;
      align-items: center;
      justify-content: space-between;
      background: rgba(20,20,20,0.95);
      padding: 8px 16px;
      border-bottom: 1px solid #e91e63;
    }
    #toolbar .logo { font-size: 16px; font-weight: bold; color: #e91e63; }
    #toolbar .viewers { font-size: 13px; color: #aaa; }

    #movie-frame {
      display: none;
      width: 100%;
      height: calc(100vh - 45px);
      border: none;
    }

    #error-box {
      display: none;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100vh;
      gap: 12px;
      text-align: center;
      padding: 20px;
    }
    #error-box h2 { color: #e91e63; font-size: 22px; }
    #error-box p { color: #999; font-size: 14px; max-width: 400px; }
    #error-debug { color: #555; font-size: 11px; margin-top: 12px; word-break: break-all; max-width: 500px; }
  </style>
</head>
<body>

  <div id="loading">
    <div class="spinner"></div>
    <h2>🍿 سينما حبيبي</h2>
    <p>جاري التحميل... Loading...</p>
  </div>

  <div id="toolbar">
    <span class="logo">🍿 سينما حبيبي • Habibi Cinema</span>
    <span class="viewers" id="viewer-count"></span>
  </div>

  <iframe id="movie-frame" allow="autoplay; fullscreen; encrypted-media" sandbox="allow-scripts allow-same-origin allow-popups allow-forms" allowfullscreen></iframe>

  <div id="error-box">
    <h2>❌ Error</h2>
    <p id="error-msg">افتح هاد من جوا ديسكورد<br>Open this from inside Discord</p>
    <div id="error-debug"></div>
  </div>

  <script type="module">
    // Load Discord SDK via esm.sh CDN (reliable ES module delivery)
    import { DiscordSDK } from 'https://esm.sh/@discord/embedded-app-sdk@2.1.0';

    const CLIENT_ID = '1585664023561506889';

    function showError(detail) {
      document.getElementById('loading').style.display = 'none';
      document.getElementById('error-box').style.display = 'flex';
      if (detail) {
        document.getElementById('error-debug').textContent = detail;
      }
    }

    async function updateViewers(sdk) {
      try {
        const { participants } = await sdk.commands.getInstanceConnectedParticipants();
        const count = participants ? participants.length : 1;
        document.getElementById('viewer-count').textContent =
          '👥 ' + count + ' watching • ' + count + ' يتفرجون';
      } catch (e) {
        document.getElementById('viewer-count').textContent = '👥 1 watching • 1 يتفرج';
      }
    }

    async function start() {
      try {
        const discordSdk = new DiscordSDK(CLIENT_ID);
        await discordSdk.ready();

        // Authorize
        const { code } = await discordSdk.commands.authorize({
          client_id: CLIENT_ID,
          response_type: 'code',
          state: '',
          prompt: 'none',
          scope: ['identify'],
        });

        // Exchange code for token
        const resp = await fetch('/api/token', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ code }),
        });
        const { access_token } = await resp.json();

        // Authenticate
        await discordSdk.commands.authenticate({ access_token });

        // Get movie URL from backend
        const urlResp = await fetch('/api/movie-url');
        const { url } = await urlResp.json();

        // Show the movie
        document.getElementById('loading').style.display = 'none';
        document.getElementById('toolbar').style.display = 'flex';
        const frame = document.getElementById('movie-frame');
        frame.src = url;
        frame.style.display = 'block';

        // Track viewers
        updateViewers(discordSdk);
        discordSdk.subscribe('ACTIVITY_INSTANCE_PARTICIPANTS_UPDATE', () => {
          updateViewers(discordSdk);
        });

      } catch (err) {
        console.error('Activity error:', err);
        showError(String(err));
      }
    }

    start();
  </script>

</body>
</html>
