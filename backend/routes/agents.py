from fastapi import APIRouter, BackgroundTasks, HTTPException

from backend.services.agent_service import (
    start_workflow,
    run_planning_agent,
    get_workflow_status
)

from backend.schemas.deal import WorkflowStatus


router = APIRouter()


@router.post("/run", response_model=WorkflowStatus)
def trigger_agent_workflow(background_tasks: BackgroundTasks):

    started = start_workflow()

    if not started:
        raise HTTPException(
            status_code=409,
            detail="Agent workflow is already running."
        )

    background_tasks.add_task(run_planning_agent)

    return get_workflow_status()


@router.get("/status", response_model=WorkflowStatus)
def agent_workflow_status():

    return get_workflow_status()