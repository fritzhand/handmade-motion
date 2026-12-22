import { Config } from "@remotion/cli/config";

// Remotion's downloaded chrome-headless-shell hangs on launch on macOS 26;
// installed Google Chrome works. Override with REMOTION_BROWSER if Chrome lives elsewhere.
const chrome = process.env.REMOTION_BROWSER ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
Config.setBrowserExecutable(chrome);
Config.setChromeMode("chrome-for-testing");
