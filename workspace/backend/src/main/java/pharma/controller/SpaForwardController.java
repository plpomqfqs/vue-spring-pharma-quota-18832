package pharma.controller;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

@Controller
public class SpaForwardController {

    @GetMapping(value = {"/{path:[^\\.]*}", "/{path:[^\\.]*}/{sub:[^\\.]*}"})
    public String forwardSpa() {
        return "forward:/index.html";
    }
}
