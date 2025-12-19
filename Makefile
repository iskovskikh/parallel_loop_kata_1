


.PHONY: app
app: check_env
	python ./app/app.py


# --- env ---
.PHONY: check_env
check_env:
ifeq (,$(wildcard .env))
	$(error .env file not found.)
endif
include .env
export
