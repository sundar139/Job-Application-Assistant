from app.models.fit import MatchedItem, MatchEvidence, MissingItem
from app.services.scoring.text_matcher import terms_match, text_contains_term


def match_required_items(
    required_items: list[str],
    candidate_items: list[tuple[str, str, str]],
) -> tuple[list[MatchedItem], list[MissingItem]]:
    matched: list[MatchedItem] = []
    missing: list[MissingItem] = []

    for required in required_items:
        found = None
        for candidate_value, source_kind, field_name in candidate_items:
            if terms_match(required, candidate_value) or text_contains_term(
                candidate_value, required
            ):
                found = (candidate_value, source_kind, field_name)
                break

        if found is not None:
            candidate_value, source_kind, field_name = found
            matched.append(
                MatchedItem(
                    item=required,
                    evidence=[
                        MatchEvidence(
                            field_name=field_name,
                            source_value=candidate_value,
                            matched_value=required,
                            source_kind=source_kind,
                        )
                    ],
                )
            )
        else:
            missing.append(
                MissingItem(
                    item=required,
                    reason="No deterministic match found in profile/projects/experience",
                )
            )

    return matched, missing
