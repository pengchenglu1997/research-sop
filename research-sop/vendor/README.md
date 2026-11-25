# vendor/

Third-party modules the skills may read are optional and are **not shipped in this repository**,
because their licence (CC BY-NC-SA 4.0) is not compatible with this repository's MIT licence.
Every pointer to `<plugin>/vendor/...` in a skill names a fallback that is shipped; when the module is absent the skill
loads the fallback and says so. To use the originals, clone the upstream project yourself into `vendor/hkust/`
(`github.com/HKUSTDial/Supervisor-Skills`) and keep its licence terms for your own copy.
