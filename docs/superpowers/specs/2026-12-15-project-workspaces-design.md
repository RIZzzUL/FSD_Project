# Project Workspaces Design

## Status and scope

This design adds local-demo project/workspace management to PackWise. A project groups a product
or product family, local member metadata and immutable recommendation versions.

The user selected local-demo-only storage. Projects and member records will not sync to another
browser or device. There will be no email invitations, cloud database, authentication for added
members or security claim based on the displayed roles.

## Goals

- Create, list, rename and delete projects for products or product families.
- Store local member records with Owner, Editor or Viewer labels.
- Keep an immutable, numbered recommendation history within each project.
- Attach existing saved calculations to projects and save new calculations into a chosen project.
- Inspect a previous version and restore its inputs to the recommendation wizard.
- Clearly show local-only behavior and report storage write failures.

## Non-goals

- Shared multi-user or multi-device workspaces.
- Invitations, identity verification or actual authorization for other people.
- Cloud persistence or Firebase/Firestore schema/rules changes.
- Replacing or removing the existing standalone saved-recommendations history.
- Overwriting old versions when a recommendation changes.

## Architecture

Add a typed workspace persistence helper separate from `saved-recommendations.ts`. It stores one
versioned JSON document under a localStorage key scoped to the current authenticated/demo user ID.
The helper owns schema parsing, project CRUD, member CRUD, version append, result assignment and
clear/write errors. Components consume the helper rather than manipulating the storage shape.

The dashboard gets a Projects navigation item and:

- A project list/create view.
- A project detail view with project overview, member list and version history.

The recommendation result's explicit save action lets the user choose a project. Assigning a
previously saved result from the existing Saved page appends that calculation as a project version.
The existing Saved page remains available as the ungrouped history.

## Data model

The local document has a top-level schema version and projects keyed by stable project ID.

Each project contains:

- Product/product-family name and optional description.
- Created and updated timestamps and owner user ID.
- Member records containing display name, email and role.
- A sequential, append-only list of recommendation versions.

Each recommendation version contains:

- Stable version ID and monotonically increasing version number within the project.
- Created timestamp and author user ID.
- Original request, wizard inputs and full engine response.
- A reference to the source saved calculation when assigned from Saved history.

Deleting a project removes its local member records and version history. Editing project metadata
does not rewrite existing snapshots.

## Role semantics

Role labels document intended collaboration permissions:

- **Owner:** manage project metadata and members, add versions, and delete the project.
- **Editor:** edit project metadata and add recommendation versions.
- **Viewer:** inspect project and version history.

Since other member records cannot authenticate in a local-only implementation, these roles are
demonstration metadata, not access control. The current signed-in/demo user remains the only
authenticated actor. UI permission previews must say this plainly and must not imply that members
have been invited or granted secure access.

## Version and restore behavior

Every explicit save into a project appends a new immutable version. Re-running or editing a
calculation does not silently alter a previous version. Version numbering is scoped to the project.
Assigning an existing saved result preserves its source creation time in its snapshot metadata and
records the assignment as the time it entered the project.

Opening a historical version restores its wizard inputs. Recalculating and saving those inputs
creates another version; the historical response remains unchanged. The version detail view shows
the calculation date, author ID, input conditions, recommendation/refusal and source response.

## Data flow and failure handling

1. The dashboard reads workspace data after the current user is known.
2. The user creates or opens a product project.
3. The wizard computes a response using the existing recommendation engine.
4. On explicit save, the UI asks for a project and appends the request, inputs and response as a
   version.
5. The project detail reloads the document and shows the new version.
6. A restore action writes the selected version's wizard data into the existing wizard draft slot
   and navigates to the requirement builder.

Malformed or unsupported stored documents must not crash rendering. Writes that fail because
storage is unavailable or full must return a visible error; the UI must not announce success.
Version creation and result assignment should be one storage write so a failed write cannot leave a
partial version.

## Validation

- Typecheck and production build the web application.
- Verify project create, edit, list and delete in the dashboard.
- Verify local members and all three role labels are retained after reload and are clearly disclosed
  as non-authenticated metadata.
- Save a calculation into a project and verify version number, source request, response and history.
- Assign an existing saved result and confirm it appears as a version without losing standalone
  history.
- Restore an older version and verify its original inputs populate the wizard.
- Exercise malformed JSON and storage write failure handling; ensure the UI surfaces failures.
- Verify existing recommendation and saved-history behavior is preserved.

## Explicit constraints and assumptions

- Browser localStorage is the persistence boundary, keyed by the existing user ID. It does not
  provide cross-device collaboration or reliable backup.
- Local storage quota varies by browser. Failures are reported rather than silently dropping a
  version.
- The default role of a newly created project is Owner for the current user.
- Existing saved results can be assigned to projects, based on the selected default in the design
  discussion.
- New versions are created only on explicit save, not on every keystroke or input edit.
