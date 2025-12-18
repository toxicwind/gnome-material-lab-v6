// OpenBar Ultimate Hybrid JS payload
try {
    if (typeof Main !== 'undefined' && Main && Main.panel) {
        Main.panel.add_style_class_name('lab-ultimate-active');
        Main.notify('Material Lab', 'Ultimate configuration applied');
    }
} catch (e) {
    // Best-effort; failures are non-fatal
}
