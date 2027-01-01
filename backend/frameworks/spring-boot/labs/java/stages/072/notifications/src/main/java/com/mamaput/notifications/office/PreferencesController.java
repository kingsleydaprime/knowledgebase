package com.mamaput.notifications.office;

import com.mamaput.notifications.messages.Preferences;
import com.mamaput.notifications.messages.Preferences.Preference;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestAttribute;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** For customers. Nobody says who they are here: the number comes from their token. */
@RestController
public class PreferencesController {

    private final Preferences preferences;

    public PreferencesController(Preferences preferences) {
        this.preferences = preferences;
    }

    @GetMapping("/preferences")
    public Preference mine(@RequestAttribute(Login.CUSTOMER) long customerId) {
        return preferences.of(customerId);
    }

    @PutMapping("/preferences")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void prefer(@RequestAttribute(Login.CUSTOMER) long customerId, @RequestBody Preference wish) {
        preferences.save(customerId, wish);
    }
}
