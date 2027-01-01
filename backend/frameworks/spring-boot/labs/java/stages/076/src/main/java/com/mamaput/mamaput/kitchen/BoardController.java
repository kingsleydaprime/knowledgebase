package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.time.Clock;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class BoardController {

    private static final ZoneId LAGOS = ZoneId.of("Africa/Lagos");

    private final Board board;
    private final ObjectProvider<BoardKeeper> keeper;   // in memory, the board can't be wrong
    private final Clock clock;

    public BoardController(Board board, ObjectProvider<BoardKeeper> keeper, Clock clock) {
        this.board = board;
        this.keeper = keeper;
        this.clock = clock;
    }

    @Tag(name = "Kitchen")
    @Operation(summary = "How many plates of each dish were ordered today, and how many are cooked")
    @GetMapping("/kitchen/plates")
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public Envelope<List<DishPlates>> plates() {
        LocalDate today = LocalDate.now(clock.withZone(LAGOS));
        return new Envelope<>(board.platesSince(today.atStartOfDay(LAGOS).toInstant()), null);
    }

    @Tag(name = "Admin")
    @Operation(summary = "Where the kitchen's board and the orders don't agree")
    @GetMapping("/admin/board/mistakes")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<List<String>> mistakes() {
        BoardKeeper here = keeper.getIfAvailable();
        return new Envelope<>(here == null ? List.of() : here.mistakes(), null);
    }

    @Tag(name = "Admin")
    @Operation(summary = "Make the kitchen's board new, from the history")
    @PostMapping("/admin/board/rebuild")
    @RequiresPermission(Action.JOBS_RUN)
    public Envelope<Map<String, Integer>> rebuild() {
        BoardKeeper here = keeper.getIfAvailable();
        return new Envelope<>(Map.of("cards", here == null ? board.open().size() : here.rebuild()), null);
    }
}
