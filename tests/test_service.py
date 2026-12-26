from service import BookingError, BookingService


def expect_error(action, status_code: int, info: str) -> None:
    try:
        action()
    except BookingError as e:
        assert e.status_code == status_code
        assert e.info == info
    else:
        raise AssertionError()

   
def control_test_without_server():
    service = BookingService(["A", "B"])
    
    r1 = service.create_booking("b1", "A", 10, 12)
    assert r1.id == "b1"
    assert service.active_ids == ["b1"]

    expect_error(lambda: service.create_booking("b2", "A", 11, 12), 409, "overlap")
    assert service.active_ids == ["b1"]

    service.create_booking("b3", "A", 12, 13)
    assert service.active_ids == ["b1", "b3"]

    service.create_booking("b4", "B", 10, 12)
    assert service.active_ids == ["b1", "b3", "b4"]

    service.cancel_booking("b1")
    assert service.active_ids == ["b3", "b4"]

    expect_error(lambda: service.create_booking("b1", "A", 10, 12), 409, "duplicate_id")
    assert service.active_ids == ["b3", "b4"]

    service.create_booking("b5", "A", 10, 12)
    assert service.active_ids == ["b3", "b4", "b5"]
