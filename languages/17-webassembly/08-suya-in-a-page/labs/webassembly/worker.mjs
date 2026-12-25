import start, { play } from "./glue/suya.js";

// Rust calls this for every line that a program prints.
globalThis.show = (text) => postMessage({ print: text });

onmessage = ({ data }) => {
  try {
    play(data);
    postMessage({ end: "" });
  } catch (problem) {
    // A mistake in the program is a normal Error. Anything else means that the module itself fell over.
    postMessage(problem.name === "Error" ? { end: problem.message } : { crash: String(problem) });
  }
};

try {
  await start();
  postMessage({ ready: true });
} catch (problem) {
  postMessage({ missing: String(problem) });
}
