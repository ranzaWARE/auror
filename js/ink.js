/* AUROR — ink on a colour.
   AurorInk.on('#2f6f9f') → 'onDark' or 'onLight': which text, white or ink
   (#111827), contrasts more with that fill, by WCAG relative luminance.
   Use it to pick .dsChip--onDark / .dsChip--onLight for a user colour. */
(function (global) {
  'use strict';
  var INK_L = 0.0103; // relative luminance of #111827
  function lum(hex) {
    var m = /^#?([0-9a-f]{6})$/i.exec(hex || '');
    if (!m) return null;
    function ch(i) {
      var v = parseInt(m[1].slice(i, i + 2), 16) / 255;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    }
    return 0.2126 * ch(0) + 0.7152 * ch(2) + 0.0722 * ch(4);
  }
  function on(hex) {
    var L = lum(hex);
    if (L === null) return 'onDark';
    return 1.05 / (L + 0.05) >= (L + 0.05) / (INK_L + 0.05) ? 'onDark' : 'onLight';
  }
  global.AurorInk = { on: on, luminance: lum };
})(window);
