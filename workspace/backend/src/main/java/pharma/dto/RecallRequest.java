package pharma.dto;

public record RecallRequest(
        String reason,
        String initiatedBy
) {
}
