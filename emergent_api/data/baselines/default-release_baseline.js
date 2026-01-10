/** CHRONOS-BROWSER v1.0 : [BASELINED: 2026-01-10 03:23] **/

// [A] AUTONOMY & CONTROL
user_pref("marionette.enabled", true); 
user_pref("marionette.port", 2828);
user_pref("remote.enabled", true);
user_pref("dom.webdriver.enabled", true);
user_pref("browser.tabs.remote.autostart", true);
user_pref("privacy.resistFingerprinting", false); 

// [B] NVIDIA 590 / 144Hz NUCLEAR PERFORMANCE
user_pref("gfx.webrender.all", true);
user_pref("gfx.webrender.compositor", true);
user_pref("gfx.webrender.compositor.force-enabled", true);
user_pref("widget.dmabuf.force-enabled", true);
user_pref("layers.acceleration.force-enabled", true);
user_pref("webgl.force-enabled", true);
user_pref("layout.frame_rate", 0); // UNRESTRICTED FRAME RATE
user_pref("nglayout.initialpaint.delay", 0);
user_pref("browser.cache.memory.capacity", 1048576); // 1GB memory cache

// [C] CHRONOS THEME ENGINE HOOKS
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);
user_pref("layout.css.backdrop-filter.enabled", true);
user_pref("svg.context-properties.content.enabled", true);
user_pref("browser.compactmode.show", true);
user_pref("browser.uidensity", 1);
user_pref("browser.tabs.drawInTitlebar", true);
user_pref("widget.gtk.rounded-bottom-corners.enabled", true);
user_pref("mozilla.widget.use-argb-visuals", true);

// [D] BYPASS ALL FRICTION
user_pref("browser.aboutConfig.showWarning", false);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.tabs.warnOnClose", false);
user_pref("browser.tabs.warnOnCloseOtherTabs", false);
user_pref("browser.warnOnQuit", false);
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("toolkit.telemetry.enabled", false);


// === bruteforce-start ===
// Label: preset_wayland-nvidia
user_pref("widget.use-xdg-desktop-portal.file-picker", 1);
user_pref("gfx.webrender.all", true);
user_pref("media.ffmpeg.vaapi.enabled", false);
user_pref("widget.wayland.use-move-to-rect", true);
user_pref("widget.dmabuf.force-enabled", true);
user_pref("gfx.webrender.compositor", true);
user_pref("gfx.webrender.compositor.force-enabled", true);
user_pref("gfx.x11-egl.force-enabled", true);
user_pref("dom.webgpu.enabled", false);
user_pref("nglayout.initialpaint.delay", 0);
user_pref("browser.tabs.remote.autostart", true);
// === bruteforce-end ===