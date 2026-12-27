package pharma.service;

import java.util.List;

public final class ApiExceptions {

    private ApiExceptions() {
    }

    public static final class ResourceNotFoundException extends RuntimeException {
        private static final long serialVersionUID = 1L;

        public ResourceNotFoundException(String message) {
            super(message);
        }
    }

    public static final class ConflictException extends RuntimeException {
        private static final long serialVersionUID = 1L;
        private final String code;

        public ConflictException(String code, String message) {
            super(message);
            this.code = code;
        }

        public String getCode() {
            return code;
        }
    }

    public static final class ValidationException extends RuntimeException {
        private static final long serialVersionUID = 1L;
        private final transient List<String> violations;

        public ValidationException(String message, List<String> violations) {
            super(message);
            this.violations = List.copyOf(violations);
        }

        public List<String> getViolations() {
            return violations;
        }
    }
}
