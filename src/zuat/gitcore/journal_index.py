"""ZuAT evidence and policy rules for the checkout's derived state."""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from zuat.gitcore.models import AssetEvidence, JournalEvent, OperationKind


def apply_observation(
    retained: Mapping[str, AssetEvidence],
    after: Iterable[AssetEvidence],
    *,
    agents: Iterable[str],
    completeness: str,
    context: str | None,
) -> dict[str, AssetEvidence]:
    """Apply one full observation; only complete ones retire unseen evidence."""
    from zuat.utils.contexts import evidence_context
    after = tuple(after)
    result = dict(retained)
    if completeness == "complete":
        selected = set(agents) or {item.ref.agent for item in after}
        result = {
            asset_id: item
            for asset_id, item in result.items()
            if item.ref.agent not in selected or evidence_context(item) not in {None, context}
        }
    result.update({item.ref.id: item for item in after})
    return result


def evidence_map(state: dict) -> dict[str, AssetEvidence]:
    from zuat.gitcore.repository import GitRegistry

    return {
        key: GitRegistry._evidence_from_dict(item)
        for key, item in state.get("observation", {}).items()
    }


def fold_event(state: dict, event: JournalEvent) -> None:
    """Fold original snapshots and later deltas into the same evidence map."""
    metadata = event.metadata
    if event.kind is OperationKind.OBSERVE:
        retained = apply_observation(
            evidence_map(state),
            event.after,
            agents=metadata.get("observation_agents", []),
            completeness=event.completeness,
            context=metadata.get("observation_context"),
        )
        state["observation"] = {key: item.to_dict() for key, item in retained.items()}
    elif event.kind is OperationKind.OBSERVE_DELTA:
        evidence = state.setdefault("observation", {})
        for key in metadata.get("observation_removed", []):
            evidence.pop(key, None)
        evidence.update({item.ref.id: item.to_dict() for item in event.after})
    elif event.kind is OperationKind.ARTIFACT_POLICY and "policy_key" in metadata:
        state.setdefault("policies", {})[metadata["policy_key"]] = metadata["policy"]
        return
    else:
        return
    state["observation_identity"] = metadata.get("observation_identity")


__all__ = ["apply_observation", "evidence_map", "fold_event"]
