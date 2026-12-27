package pharma.service;

import java.util.Map;
import org.springframework.stereotype.Service;
import pharma.model.Clinic;

/**
 * V1 baseline stub for controlled-substance quota checks.
 * Requirement change evolves this service to enforce DB-locked rolling 30-day clinic caps.
 */
@Service
public class QuotaService {

    public void validateControlledQuotas(Clinic clinic, Map<String, Integer> controlledQuantities) {
        // V1 baseline does not enforce rolling 30-day controlled-substance quotas.
    }
}
