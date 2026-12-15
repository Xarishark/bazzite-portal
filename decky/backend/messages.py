"""English presentation text; keep machine identifiers out of user messages.

Gettext integration is intentionally deferred. Reuse Portal's full wording where
the meaning matches, and keep placeholders intact for later catalog extraction.
"""

NOT_INSTALLED = "Bazzite Portal is not installed."
UNAVAILABLE = "The Bazzite Portal background worker is not running. Open Bazzite Portal or reconnect to try again."
CONNECTION_LOST = "The connection to Bazzite Portal was lost. Reconnect to read the current operation status."
BUSY = "Another system operation is running. Wait for it to finish."
INVALID_ACTION = "This action is unavailable."
CHANGED = "Deployment information changed. Review it again."
CACHE_CHANGED = "The download cache changed. Review the updated details and confirm again."
REQUEST_FAILED = "The operation request failed. Open Logs for details."
REQUEST_UNCERTAIN = "The connection was lost after submitting the request. The operation may still be running. Reconnect to check its status."
NORMAL_USER = "Bazzite Portal must run as the logged-in user."
BUS_UNAVAILABLE = "The user session bus is unavailable."
MALFORMED_SNAPSHOT = "The update monitor returned an invalid snapshot."

# These mirror the pure target-description errors in maintenance/rollback_cancel.py.
DEPLOYMENT_UNAVAILABLE = "RPM-OSTree deployment data is unavailable."
TRANSACTION_ACTIVE = "An RPM-OSTree transaction is active."
DEPLOYMENT_LIST_INVALID = "RPM-OSTree deployment list is missing, empty, or too large."
DEPLOYMENT_LIST_MALFORMED = "RPM-OSTree deployment list is malformed."
DEPLOYMENT_IDENTITY_INVALID = "A deployment identity or state is incomplete or malformed."
DEPLOYMENT_AMBIGUOUS = "Deployment identities are ambiguous."
STAGED_DEPLOYMENT = "A staged deployment must be resolved before canceling rollback."
BOOTED_INVALID = "Expected exactly one running deployment."
IDENTITY_TOO_LARGE = "Deployment identity data is too large to confirm safely."
NO_ROLLBACK = "No rollback is scheduled."
DIFFERENT_STATEROOTS = "The selected and running deployments belong to different stateroots."
UNKNOWN = "Unknown"
INSTALLER_UNAVAILABLE = "Could not check the bundled Decky plugin. Open Bazzite Portal to manage it."
INSTALLER_CHANGED = "The bundled plugin changed. Refresh its status and try again."

STEAM_FAILED = "Could not add Bazzite Portal to Steam. Open Logs for details."
AUTO_UPDATES_UNAVAILABLE = "Could not read or change automatic update scheduling."

# Failed update steps. These mirror the Portal's bazzite_portal/core/errors.py
# wording so the panel and the desktop give the same guidance.
STEP_FAILED = "Update failed. Open the update log for details."
STEP_REPORTED_FAILURE = "This update module reported a failure."
STEP_NO_SPACE = "Not enough free space. Free up space and try again. System updates need at least {minimum_free_space} free space on the installation drive."
STEP_SIGNATURE = "The download's signature could not be verified. Try again later. If the problem continues, open Logs for details."
STEP_CHECKSUM = "A downloaded file failed checksum verification. Try again later and check the operation log if the problem continues."
STEP_LAYER_CONFLICT = "A package conflict is blocking this system change. Review your layered apps in System Management, then try again."
STEP_SERVER_BUSY = "The download server is busy. Wait a little and try again."
STEP_CONNECTION = "Could not connect to the download server. Check your connection and try again."
STEP_REPOSITORY = "Could not download software repository information. Try again later. If this continues, check your repository settings or open Logs."
STEP_PACKAGES_NOT_FOUND = "These layered apps are no longer available, so the system update cannot continue: {packages}. Remove them in System Management → Remove layered apps, then update again."
