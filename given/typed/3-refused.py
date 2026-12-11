    except httpx.ConnectError:  # the copy refused: the request never arrived, so another copy may take it
        log.warning("%s refused the connection. Marked down, trying another copy.", copy)
        pool.mark_down(copy)
        return await forward(request)
