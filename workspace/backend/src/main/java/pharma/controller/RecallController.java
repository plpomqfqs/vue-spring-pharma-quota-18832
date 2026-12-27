package pharma.controller;

import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import pharma.dto.RecallRequest;

/**
 * V1 baseline placeholder for lot recall quarantine workflows.
 * Requirement change implements atomic lot quarantine and RECALL_HOLD transitions here.
 */
@RestController
@RequestMapping("/api")
public class RecallController {

    @PostMapping("/lots/{lotCode}/recall")
    public ResponseEntity<Map<String, Object>> recallLot(
            @PathVariable String lotCode,
            @RequestBody(required = false) RecallRequest request
    ) {
        return ResponseEntity.status(HttpStatus.NOT_IMPLEMENTED).body(Map.of(
                "error", "NOT_IMPLEMENTED",
                "message", "Lot recall quarantine workflow is not implemented in V1 baseline",
                "lotCode", lotCode
        ));
    }
}
