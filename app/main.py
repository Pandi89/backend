from fastapi import FastAPI
from app.api import employee_routes, auth_routes, onboarding_routes, user_routes, business_unit_routes, \
    department_routes, designation_routes, document_routes, role_routes, client_routes, project_routes, \
    leave_type_routes, holiday_calendar_routes, leave_allocation_routes, leave_routes, country_router, \
    state_router, city_router, weekend_config_router, timesheet_routes, employee_project_routes, project_task_routes, \
    timesheet_entry_routes
from app.core.exceptions import AppException, app_exception_handler


app = FastAPI(title="ApeironOne ERP Backend")

app.include_router(employee_routes.router, prefix="/employees", tags=["Employees"])
app.include_router(auth_routes.router, prefix="/auth", tags=["Auth"])
app.include_router(onboarding_routes.router, prefix="/onboarding")
app.include_router(user_routes.router, prefix="/users", tags=["Users"])
app.include_router(business_unit_routes.router, prefix="/business-units", tags=["Business Units"])
app.include_router(department_routes.router, prefix="/departments", tags=["Departments"])
app.include_router(designation_routes.router, prefix="/designations", tags=["Designations"])
app.include_router(document_routes.router, prefix="/documents", tags=["Documents"])
app.include_router(role_routes.router, prefix="/roles", tags=["Roles"])
app.include_router(client_routes.router, prefix="/clients", tags=["Clients"])
app.include_router(project_routes.router, prefix="/projects", tags=["Projects"])
app.include_router(leave_type_routes.router, prefix="/leave-types", tags=["Leave Types"])
app.include_router(holiday_calendar_routes.router, prefix="/calendar", tags=["Holiday Calendar"])
app.include_router(leave_allocation_routes.router, prefix="/leave-allocation", tags=["Leave Allocation"])
app.include_router(leave_routes.router, prefix="/leaves", tags=["Leaves"])
app.include_router(country_router.router, prefix="/countries", tags=["Countries"])
app.include_router(state_router.router, prefix="/states", tags=["States"])
app.include_router(city_router.router, prefix="/cities", tags=["City"])
app.include_router(weekend_config_router.router, prefix="/weekend", tags=["Weekend"])
app.include_router(timesheet_routes.router, prefix="/timesheets", tags=["Timesheets"])
app.include_router(employee_project_routes.router, prefix="/employee-projects", tags=["Employee Projects"])
app.include_router(project_task_routes.router, prefix="/project-tasks", tags=["Project Tasks"])
app.include_router(timesheet_entry_routes.router, prefix="/timesheet-entries", tags=["Timesheet Entries"])



app.add_exception_handler(AppException, app_exception_handler)


