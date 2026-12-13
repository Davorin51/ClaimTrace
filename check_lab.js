const fs = require('node:fs');
const assert = require('node:assert');
const vm = require('node:vm');
const elements = {};
const document = {getElementById: id => elements[id] ??= {}};
const html = fs.readFileSync('reports/ReviewLab.html','utf8');
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document});
for(let i=0;i<7;i++){
  elements.accept.onclick();
  assert.match(elements.feedback.textContent,/Inspect/);
  elements.inspect.onclick();
  elements[i===1?'accept':'revise'].onclick();
  assert.match(elements.feedback.textContent,/^Correct/);
  elements.next.onclick();
}
assert.match(elements.progress.textContent,/Case 1 .*Correct 0/);
console.log('All seven review paths and restart passed');
