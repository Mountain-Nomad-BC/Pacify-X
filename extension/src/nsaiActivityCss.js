'use strict';

module.exports = `
:root {
  --px-line: color-mix(in srgb, var(--vscode-foreground) 16%, transparent);
  --px-cyan: #67d7ff;
  --px-green: #77e6ac;
  --px-warn: #f0c76a;
  --px-bad: #ff8484;
}
* { box-sizing: border-box; }
body { margin: 0; padding: 10px; color: var(--vscode-foreground); background: var(--vscode-sideBar-background); font: 12px var(--vscode-font-family); }
button, textarea { color: inherit; font: inherit; }
header, .event-heading { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
h1 { margin: 2px 0 8px; font-size: 15px; }
h2 { margin: 12px 0 6px; font-size: 12px; }
.eyebrow, .metric-label { color: var(--px-cyan); font-size: 9px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; }
.status { padding: 7px; border-left: 2px solid var(--px-line); overflow-wrap: anywhere; }
.status[data-state="healthy"] { border-color: var(--px-green); }
.status[data-state="degraded"] { border-color: var(--px-warn); }
.status[data-state="unavailable"] { border-color: var(--px-bad); }
.metrics { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 5px; }
.metric { display: grid; gap: 4px; padding: 7px; border: 1px solid var(--px-line); border-radius: 6px; }
.metric strong { font-size: 13px; }
ol { list-style: none; margin: 0; padding: 0; }
.event { padding: 7px 2px; border-bottom: 1px solid var(--px-line); overflow-wrap: anywhere; }
.event.started { border-left: 2px solid var(--px-cyan); padding-left: 6px; }
.event.failed { border-left: 2px solid var(--px-bad); padding-left: 6px; }
.event.succeeded { border-left: 2px solid var(--px-green); padding-left: 6px; }
.badge { border: 1px solid var(--px-line); border-radius: 10px; padding: 1px 5px; font-size: 9px; }
.subtle, .empty { opacity: .7; }
time { display: block; margin-top: 3px; font-size: 10px; }
p { margin: 4px 0 0; }
form { display: grid; gap: 6px; margin-top: 12px; padding-top: 8px; border-top: 1px solid var(--px-line); }
label { font-weight: 600; }
textarea { width: 100%; resize: vertical; padding: 6px; background: var(--vscode-input-background); border: 1px solid var(--vscode-input-border, var(--px-line)); border-radius: 4px; }
button { justify-self: end; padding: 4px 8px; border: 1px solid var(--px-line); border-radius: 4px; background: var(--vscode-button-background); color: var(--vscode-button-foreground); cursor: pointer; }
button:focus-visible, textarea:focus-visible { outline: 1px solid var(--vscode-focusBorder); outline-offset: 1px; }
`;
