package com.mamaput.mamaput.mcp;

import java.time.OffsetDateTime;

/** One tool that an assistant used. The result is "ok", "asked", or the code of what went wrong. */
public record DiaryEntry(OffsetDateTime at, String app, String tool, String result, Long orderId) { }
