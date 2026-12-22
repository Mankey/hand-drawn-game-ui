// look.js - the look of THIS game. Fill it in before you draw anything. Nothing here is a recommendation, the values are only placeholders.
// How to choose: <skill>/references/art-direction.md
window.LOOK = {
  // colours -------------------------------------------------- five or six, named after things in your game
  ink: '#201a2b',        // lines and hard shadows: the darkest tone of your palette, never pure black
  paper: '#f4f0e6',      // small notes, tickets, price of nothing
  accent: '#f2c230',     // active tab, highlights
  buy: '#4bb04f', buyDark: '#2b7f3a',   // ONLY for things you can buy or press to spend
  hot: '#d9432f',        // close, alarms, counters
  info: '#3b8fd0',       // odds, help
  // lettering ------------------------------------------------ d = loud, b = calm and small, i = extra. More fonts: scripts/get_font.py
  fonts: { d: ['Anton', 400, 'normal'], b: ['Barlow Condensed', 800, 'normal'], i: ['Barlow Condensed', 900, 'italic'],
    n: ['Dela Gothic One', 400, 'normal'] },   // digits inside loud text. Its 1 has a foot: in most comic fonts 149 reads as 749. Remove only if your loud font has a clear 1
  track: -.035,          // space between loud letters. Wide fonts -.035, narrow or slanted ones 0 to .05
  // the hand ------------------------------------------------- how shapes are made
  border: 3.4,           // ink border around shapes, 0 = cut paper without a line
  rim: 0, rimColor: '#ffffff',   // white rim inside the border = sticker
  shadow: 4,             // hard shadow, 0 = none
  wild: 1,               // 0 = tidy, 1 = lively, 1.8 = chaos
  rough: 3.1,            // how much edges tremble
  boil: 8, onTwos: 12,   // line changes and character steps per second
  currency: 'coin',      // price symbol: 'coin', 'robux', 'none' or the name of an icon in art/, e.g. 'ic_gem'
  size: [874, 402],      // phone in landscape. PC: open with ?w=1280&h=720
};
