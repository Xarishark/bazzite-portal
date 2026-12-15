import { useEffect, useState } from "react";
import { DialogButton, Focusable, PanelSection, PanelSectionRow, ProgressBar } from "@decky/ui";
import { Action, Module, State } from "./types";
import { bootedIdentity } from "./actions";
import { format, messages as m } from "./messages";
import { RELEASE_NOTES_ROUTE } from "./release-notes/ReleaseNotes";
import { LOGS_ROUTE } from "./Logs";
import { Throbber } from "./Throbber";
import { BazziteIcon } from "./BazziteIcon";
import { updatesViewed } from "./state";
import checkIcon from "../../bazzite_portal/assets/icons/hicolor/scalable/actions/bazzite-portal-circle-check-symbolic.svg?raw";
import failedIcon from "../../bazzite_portal/assets/icons/hicolor/scalable/actions/bazzite-portal-circle-x-symbolic.svg?raw";

// The shared worker acknowledges confirmed success/failure only. Unknown history
// can still be dismissed for this plugin session without changing that evidence.
let dismissedUnknownRun = "";

export function UpdateButton({label, disabled, busy, unavailable, onClick}: {
  label: string; disabled?: boolean; busy?: boolean; unavailable?: boolean; onClick: () => void;
}) {
  return <div className="portal-update-button portal-action" data-unavailable={unavailable}><DialogButton className="portal-panel-button" disabled={disabled}
    onClick={onClick}><span className="portal-action-label"><span className="portal-update-label">
      <span className="portal-update-symbol"><BazziteIcon /></span><span>{label}</span>
    </span>{busy ? <Throbber /> : null}</span></DialogButton></div>;
}

function ComponentProgress({step, deploymentReady}: {step: Module; deploymentReady: boolean}) {
  const fraction = typeof step.fraction === "number" && Number.isFinite(step.fraction) && step.fraction >= 0 && step.fraction <= 1
    ? step.fraction : null;
  const running = step.status === "running";
  const name = step.id === "system" ? m.system : step.name;
  const noSystemUpdate = step.id === "system" && step.status === "skipped" && step.detail === m.systemCurrent;
  const success = step.status === "success" || noSystemUpdate;
  const failed = step.status === "failed";
  const finished = step.status === "finished";
  const icon = success || finished ? checkIcon : failed ? failedIcon : "";
  const detail = step.status === "finished" ? m.finished : step.status === "pending" ? m.waiting
    : step.status === "success" && ["system", "brew", "flatpak"].includes(step.id)
      ? step.id === "system" && deploymentReady ? m.restartRequired : m.updated
    : noSystemUpdate ? m.systemCurrent : step.detail
      || (step.status === "failed" ? m.failed : step.status === "skipped" ? m.skipped : m.statusUnknown);
  const subtitle = step.error || detail;
  // Casks UUPD skipped for needing sudo; same note as the desktop row.
  const manual = (step.status === "success" || failed) && Array.isArray(step.manual) ? step.manual : [];
  return <div className="portal-panel-component">
    <span className="portal-step-indicator">
      {running ? <Throbber /> : icon ? <span role="img" aria-label={success ? m.completed : failed ? m.failed : m.finished}
        className={success ? "portal-result-icon-success" : failed ? "portal-result-icon-failed" : "portal-step-unverified"}
        dangerouslySetInnerHTML={{__html: icon}} /> : null}
    </span>
    <div className="portal-step-content">
      <strong title={name}>{name}</strong>
      {/* A failure explains what to do next, so it wraps instead of being cut off. */}
      <span className={failed ? "portal-step-detail portal-step-detail-wrap" : "portal-step-detail"}
        role={step.error ? "alert" : undefined} title={subtitle}>{subtitle}</span>
      {manual.length ? <span className="portal-step-detail portal-step-detail-wrap">
        {format(m.brewManual, {apps: manual.join(", "), command: manual.join(" ")})}</span> : null}
      {running && fraction !== null ? <ProgressBar nProgress={fraction * 100} /> : null}
    </div>
  </div>;
}

export function Updates({state, action, sending, visible, onUpdate, onBack, showLogs, feedback = "", navigate}: {
  state: State; action: Action; sending: boolean; onUpdate: () => void;
  showLogs: boolean; feedback?: string; visible: boolean; onBack: () => void; navigate: (path: string) => void;
}) {
  const snapshot = state.snapshot;
  const updateRun = snapshot?.operation === "update";
  const runningUpdate = updateRun && Boolean(snapshot?.running);
  const startingUpdate = sending || (state.request_pending && state.pending_action === "update");
  const blockedReason = !runningUpdate && !startingUpdate ? action.reason : "";
  // UUPD's over-a-month warning; UUPD sends the notification itself.
  const outdated = Boolean(snapshot?.outdated && !snapshot.running && !snapshot.deployment);
  const notice = !runningUpdate && !startingUpdate ? feedback || blockedReason || (outdated ? m.outdated : "") : "";
  const [visibleRun, setVisibleRun] = useState("");
  const run = updateRun ? snapshot?.run || "" : "";
  const completed = Boolean(run && !runningUpdate && ["success", "failed", "skipped", "unknown"].includes(snapshot?.result || ""));
  useEffect(() => {
    if (!visible) {setVisibleRun(""); return;}
    if (!completed || snapshot?.result_viewed_run === run || (snapshot?.result === "unknown" && dismissedUnknownRun === run)) return;
    setVisibleRun(run);
    if (snapshot?.result === "unknown") return () => {dismissedUnknownRun = run;};
    void updatesViewed(run).catch(() => {});
  }, [visible, completed, run, snapshot?.result, snapshot?.result_viewed_run]);
  const dismissed = completed && (snapshot?.result_viewed_run === run || (snapshot?.result === "unknown" && dismissedUnknownRun === run)) && visibleRun !== run;
  const identity = bootedIdentity(snapshot);
  const steps: Module[] = !updateRun || dismissed ? snapshot?.module_plan || (snapshot?.modules || []).map(step => ({id: step.id, name: step.name, status: "pending"}))
    : snapshot?.modules?.length ? snapshot.modules : snapshot?.module_plan || [];
  return <Focusable {...{focusable: false}} flow-children="column" onCancelActionDescription={m.back}
    onCancel={event => {event.preventDefault(); event.stopPropagation(); onBack(); return true;}}>
    <PanelSection>
      <PanelSectionRow><UpdateButton label={startingUpdate ? m.requestPending : action.label}
        unavailable={Boolean(action.reason) || startingUpdate} busy={runningUpdate || startingUpdate}
        onClick={() => {if (runningUpdate || startingUpdate || blockedReason) return; onUpdate();}} /></PanelSectionRow>
      {notice ? <PanelSectionRow><div className="portal-panel-status" role="status">{notice}</div></PanelSectionRow> : null}
      <PanelSectionRow><DialogButton className="portal-panel-button"
        disabled={state.connection !== "connected" || !identity.bootedVersion || !identity.channel}
        onClick={() => navigate(RELEASE_NOTES_ROUTE)}>{m.releaseNotes}</DialogButton>
        {!identity.bootedVersion ? <div className="portal-panel-status">{m.notesIdentity}</div> : null}</PanelSectionRow>
      {steps.filter(step => !(step.status === "skipped" && step.source === "config")).map(step =>
        <PanelSectionRow key={step.id}><ComponentProgress step={step} deploymentReady={Boolean(snapshot?.deployment)} /></PanelSectionRow>)}
      {runningUpdate && !steps.length ? <PanelSectionRow><div className="portal-panel-activity"><Throbber /><span>{snapshot?.stage || m.updating}</span></div></PanelSectionRow> : null}
      {snapshot && completed && !dismissed ? <PanelSectionRow><div className="portal-panel-status">{snapshot.result === "success" ? m.succeeded : snapshot.result === "skipped" ? snapshot.stage || m.skipped : snapshot.result === "unknown" ? m.statusUnknown : m.operationFailed}</div></PanelSectionRow> : null}
      {showLogs ? <PanelSectionRow><DialogButton className="portal-panel-button" disabled={!snapshot} onClick={() => navigate(LOGS_ROUTE)}>{m.logs}</DialogButton></PanelSectionRow> : null}
    </PanelSection>
  </Focusable>;
}
