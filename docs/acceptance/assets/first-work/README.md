# First manual work and workspace creation recovery

At 1939604e41d33de53fbb68e87cebdb05d42bf6dd the web suite passed 140
tests and the production build passed. Seven real-API browser cases passed
in 49.09 seconds with no skips. The JSON receipt includes synthetic Task IDs,
observed routes and screenshots from the same directory-to-Home journey.

The signed administrator entered a blank workspace, created a Task with just
a title and expected result, checked the exact detail route and found it in
Work. The cases also exercise keyboard validation, long mixed-direction text,
read-only and archived scopes, and current access from a direct creation URL.

A separate case let the real create POST commit and dropped its confirmation
before delivery to the browser. The previous directory link returned zero
matching workspaces after this committed request. The corrected link fetched
the directory, found the exact new workspace, and produced one creation POST.

During initial mobile verification, a loose selector found the hidden sidebar
copy of the outcome, and a title-only link lookup missed the accessible owner
and status suffix. Both checks now target the visible Task detail and Work
link. An independent 320px run also reproduced the Account control extending
to x=370 before inclusion of the merged UX-03 header correction.
