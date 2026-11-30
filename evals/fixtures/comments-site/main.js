/* header comment: signature moment lives here */
// A line comment that names a recipe.
const url = "https://example.com//a"; // trailing comment
const tmpl = `template // not a comment ${ /* inner comment */ 1 + 1 } done`;
const re = /['"]\/\/[a-z]+/g; /* regex with quotes and slashes */
const half = 10 / 2 / 5; // division, not a regex
function f() { return /x\/\/y/.test("x//y"); } // after a block
document.getElementById('status').textContent =
  [url, tmpl, re.test("'//abc"), half, f()].join(' | ');
