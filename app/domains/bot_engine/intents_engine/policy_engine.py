class PolicyEngine:
    # tone_resolution
    def is_tone_allowed(self, tone: str) -> bool:
        ...

    def forced_tone(self) -> Optional[str]:
        ...

    def default_tone(self) -> str:
        return "neutral"

    # language_auto_detection
    def language_auto_detect_enabled(self) -> bool:
        return True  # enterprise override possible

    def allowed_languages(self) -> list[str]:
        return ["en", "es", "fr", "de"]  # supported languages

    def default_language(self) -> str:
        return "en"

    def notify_user_on_auto_detect(self) -> bool:
        return True  # can be disabled in silent mode
        
    def skippable_steps(self) -> list[str]:
        """
        Return list of workflow steps that are allowed to be skipped
        """
        return ["optional_email", "survey_feedback", "secondary_phone"]

    def notify_user_on_skip(self) -> bool:
        """
        Whether the user should be notified when a step is skipped
        """
        return True

    def is_repeatable(self, step_name: str) -> bool:
        """
        Return True if the step is allowed to be repeated.
        """
        repeatable_steps = ["user_name", "email", "survey_feedback"]
        return step_name in repeatable_steps

    def notify_user_on_repeat(self) -> bool:
        """
        Whether the user should be notified when repeating a step
        """
        return True
    def allowed_languages(self):
        """
        Return a list of allowed languages for this bot session.
        """
        return ["en", "es", "fr", "de"]

    def default_language(self):
        """
        Default fallback language if detection fails or policy restricts.
        """
        return "en"

    def notify_user_on_language_change(self) -> bool:
        """
        Whether the user should be notified when the language is auto-detected
        """
        return True