export const SETUP_DONE_KEY = "svc_setup_done";

export function isSetupDone(): boolean {
  return localStorage.getItem(SETUP_DONE_KEY) === "1";
}

export function markSetupDone() {
  localStorage.setItem(SETUP_DONE_KEY, "1");
}

export function postLoginPath(): string {
  return isSetupDone() ? "/" : "/setup";
}
