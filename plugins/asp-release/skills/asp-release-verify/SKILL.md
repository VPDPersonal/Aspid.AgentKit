---
name: asp-release-verify
description: Verify release provenance and channel availability. Check whether a binary matches a CI build, store submission or public download using commits, versions and hashes.
---

# Release verification

Work read-only. Download to temporary files and preserve supplied artifacts.
Establish expected contents from the repository's release process and validators.

## Trace the source

1. Identify the repository, requested channels and version or PR. Honor any specific tag, run or file.
   Resolve the actual remote tag to its commit, peeling annotated tags.
   For an unreleased candidate use the current PR head. Record candidate or release SHA separately from build SHA.
2. Identify the run and attempt that produced the artifact. Verify commit, workflow, outcome and relevant jobs.
   Confirm packaging and required tests ran and passed. A prior green run or a different PR commit is insufficient.
   On GitHub, inspect run and job records, the run's artifact list, release record and remote tag.
3. Trace the workflow from sources to output. Some channels use generated package trees with separate commits.
   Check the corresponding Git refs against workflow outputs and package contents,
   including the version and bundled changelog when applicable.
   If a submitted binary comes from a different SHA, verify its own run and report both SHAs.
   Compare build inputs before claiming equivalence to the tagged sources.

## Verify the artifact

- Download the exact artifact from the selected run or use the supplied copy.
  `gh run download <run-id> --repo <owner/repo> --name <artifact-name> --dir <temp-dir>`
  extracts the outer GitHub Actions wrapper. Hash the inner deliverable, such as the submitted extension ZIP.
- Test archive integrity before inspecting or extracting contents.
  Verify version and expected files. Use the applicable package validator from the matching revision.
- Compare SHA-256 across available copies of the same deliverable from CI, the independently identified
  submission and the public download. To establish submission identity, use the actual submitted file.
  A matching name or version is insufficient. Attribute user statements to the user.
  Identify missing evidence when CI artifacts expired or submissions are inaccessible.

## Check distribution and report

Check each requested channel directly. For GitHub, verify the exact tag's release, draft or prerelease status,
and expected download or Git package URL. Test public access as an ordinary visitor.
For stores, distinguish submission, approval and public availability using publisher records and public listings.
A listing can verify the available version. A checksum requires evidence tied to the actual file.

Lead with the verdict and version. Include applicable SHAs, run and artifact IDs, SHA-256 hashes and evidence links.
Identify skipped or failed checks, unresolved questions and channels still pending even when another channel is live.
