// Rupees for visitors in India, dollars for everyone else. Read from the device's time zone, so nothing is sent anywhere.
try { if (/^Asia\/(Kolkata|Calcutta)$/.test(Intl.DateTimeFormat().resolvedOptions().timeZone)) document.documentElement.classList.add("in"); } catch {}
