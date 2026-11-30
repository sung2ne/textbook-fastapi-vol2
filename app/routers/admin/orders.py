from fastapi import APIRouter, Depends, Request, HTTPException, Form
from fastapi.responses import RedirectResponse
from sqlmodel import Session

from app.database import get_session
from app.dependencies import get_templates, get_current_admin_user
from app.crud import order as order_crud
from app.services.toss import cancel_payment
from app.models import OrderStatus, PaymentStatus

router = APIRouter(prefix="/admin/orders", tags=["admin-orders"])

@router.post("/{order_id}/cancel")
async def admin_cancel_order(
    order_id: int,
    cancel_reason: str = Form(...),
    session: Session = Depends(get_session),
    admin = Depends(get_current_admin_user)
):
    """관리자 주문 취소"""
    order = order_crud.get_order(session, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="주문을 찾을 수 없습니다")

    # 이미 취소했거나 배송이 시작된 주문은 취소하지 않습니다
    if order.status in (OrderStatus.CANCELLED, OrderStatus.SHIPPING, OrderStatus.DELIVERED):
        raise HTTPException(status_code=400, detail="취소할 수 없는 주문입니다")

    # 결제 취소 (결제가 완료된 주문만)
    if (order.payment and order.payment.payment_key
            and order.payment.status == PaymentStatus.COMPLETED):
        result = await cancel_payment(order.payment.payment_key, cancel_reason)

        if not result["success"]:
            error = result["error"]
            raise HTTPException(
                status_code=400,
                detail=f"결제 취소 실패: {error.get('message')}"
            )

        order.payment.status = PaymentStatus.CANCELLED
        session.add(order.payment)

    # 주문 취소
    order_crud.cancel_order(session, order)

    return RedirectResponse(url=f"/admin/orders/{order_id}", status_code=303)
