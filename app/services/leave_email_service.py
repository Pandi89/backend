from app.utils.email import send_email


# =========================
# COMMON HTML TEMPLATE
# =========================
def build_leave_email(leave, title, status, reason=None):
    return f"""
    <html>
    <body style="font-family:Arial;">
        <h2 style="color:blue;">{title}</h2>

        <table border="1" cellpadding="10" cellspacing="0">
            <tr>
                <td><b>Start Date</b></td>
                <td>{leave.start_date}</td>
            </tr>
            <tr>
                <td><b>End Date</b></td>
                <td>{leave.end_date}</td>
            </tr>
            <tr>
                <td><b>No of Days</b></td>
                <td>{leave.no_of_days}</td>
            </tr>
            <tr>
                <td><b>Comments</b></td>
                <td>{leave.comments or '-'}</td>
            </tr>
            {"<tr><td><b>Reason</b></td><td>"+reason+"</td></tr>" if reason else ""}
        </table>

        <br>
        <p>Status: <b>{status}</b></p>

        <br>
        <p>Thanks,<br>ApeironOne HR System</p>
    </body>
    </html>
    """


# =========================
# SEND APPLY EMAIL
# =========================
def send_apply_email(user_email, leave, cc_list):
    html = build_leave_email(
        leave,
        title="Leave Request Submitted",
        status="PENDING APPROVAL"
    )

    send_email(
        to_email=user_email,
        subject="Leave Request Submitted",
        body=html,
        cc_emails=cc_list
    )


# =========================
# SEND APPROVE EMAIL
# =========================
def send_approve_email(user_email, leave, cc_list):
    html = build_leave_email(
        leave,
        title="Leave Approved",
        status="APPROVED"
    )

    send_email(
        to_email=user_email,
        subject="Leave Approved",
        body=html,
        cc_emails=cc_list
    )


# =========================
# SEND REJECT EMAIL
# =========================
def send_reject_email(user_email, leave, cc_list, reason):
    html = build_leave_email(
        leave,
        title="Leave Rejected",
        status="REJECTED",
        reason=reason
    )

    send_email(
        to_email=user_email,
        subject="Leave Rejected",
        body=html,
        cc_emails=cc_list
    )