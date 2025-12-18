// ~/.config/tahoe/boot.js - FINAL ASYNC VERSION
(function(scope) {
    // If 'Main' was injected by the bridge, use it.
    // If not, try to find it in global scope (legacy).
    var Main = scope || globalThis.Main;

    let attempts = 0;
    const MAX_ATTEMPTS = 50;

    function applyPayload() {
        attempts++;
        
        // CHECK: Is the Shell UI ready?
        if (Main && Main.panel && Main.layoutManager) {
            try {
                // THE PAYLOAD LOGIC
                Main.panel.add_style_class_name('lab-ultimate-active');
                
                // Optional: Force a style reload if needed
                Main.layoutManager.uiGroup.add_style_class_name('tahoe-refresh-' + Date.now());
                
                log('[Tahoe] GENESIS PAYLOAD APPLIED (Attempt ' + attempts + ')');
                if (Main.notify) Main.notify('Material Lab', 'Genesis Cycle Active');
            } catch(e) {
                log('[Tahoe] Payload Error: ' + e);
            }
            return false; // Stop loop
        }

        if (attempts >= MAX_ATTEMPTS) {
            log('[Tahoe] TIMEOUT: UI never became ready.');
            return false;
        }

        // Retry in 200ms
        return true;
    }

    // Start the Spin-Wait
    const GLib = imports.gi.GLib;
    GLib.timeout_add(GLib.PRIORITY_DEFAULT, 200, applyPayload);

})(arguments[0]);