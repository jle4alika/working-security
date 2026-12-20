"""Предвыдачная проверка наряда-допуска М14."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ParticipantCheck:
    employee_id: str
    role: str
    blockers: list[str] = field(default_factory=list)


@dataclass
class PermitValidationResult:
    ready: bool
    blockers: list[str] = field(default_factory=list)
    participants: list[ParticipantCheck] = field(default_factory=list)


def validate_permit_issue(
    *,
    workflow_status: str,
    valid_from,
    valid_until,
    participants: list[tuple[str, str, bool | None, bool | None, bool | None]],
) -> PermitValidationResult:
    blockers: list[str] = []
    if workflow_status != "draft":
        blockers.append("Наряд не в статусе черновика")
    if valid_from is None or valid_until is None:
        blockers.append("Укажите срок действия наряда")
    if not participants:
        blockers.append("Добавьте участников наряда")

    pchecks: list[ParticipantCheck] = []
    has_executor = False
    for emp_id, role, training, medical, ppe in participants:
        p_block: list[str] = []
        if role == "executor":
            has_executor = True
        if training is False:
            p_block.append("обучение")
        if medical is False:
            p_block.append("медосмотр")
        if ppe is False:
            p_block.append("СИЗ")
        if training is None or medical is None or ppe is None:
            p_block.append("проверки не завершены")
        pchecks.append(ParticipantCheck(employee_id=emp_id, role=role, blockers=p_block))

    if not has_executor:
        blockers.append("Нужен исполнитель работ")

    for pc in pchecks:
        if pc.blockers:
            blockers.append(f"Участник {pc.employee_id}: {', '.join(pc.blockers)}")

    return PermitValidationResult(
        ready=not blockers,
        blockers=blockers,
        participants=pchecks,
    )
