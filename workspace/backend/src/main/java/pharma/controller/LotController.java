package pharma.controller;

import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import pharma.model.SkuLot;
import pharma.repository.LotRepository;

@RestController
@RequestMapping("/api/lots")
public class LotController {

    private final LotRepository lotRepository;

    public LotController(LotRepository lotRepository) {
        this.lotRepository = lotRepository;
    }

    @GetMapping({"", "/"})
    public List<SkuLot> listLots(
            @RequestParam(required = false) String schedule,
            @RequestParam(required = false) String search
    ) {
        return lotRepository.findAll(schedule, search);
    }
}
