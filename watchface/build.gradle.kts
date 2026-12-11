plugins {
    alias(libs.plugins.android.application)
}

android {
    enableKotlin = false
    namespace = "de.neonpulse.watchface"
    compileSdk = 36

    defaultConfig {
        applicationId = "de.neonpulse.watchface"
        // Testvarianten (-PnpVariant=a) bekommen ein eigenes Paket und lassen sich
        // parallel zur normalen Version installieren.
        (project.findProperty("npVariant") as String?)?.let { applicationIdSuffix = ".test$it" }
        // Wetterdaten brauchen Watch Face Format v2 -> ab Wear OS 5 (API 34).
        // Die Pixel Watch 4 läuft mit Wear OS 6 und ist damit abgedeckt.
        minSdk = 34
        targetSdk = 36
        // Jeder GitHub-Build bekommt eine höhere Versionsnummer, damit er sich
        // über die vorherige Version installieren lässt.
        versionCode = (System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInt()
        versionName = "1.0.${System.getenv("GITHUB_RUN_NUMBER") ?: "0"}"
    }

    // Fester Schlüssel statt des zufälligen Debug-Schlüssels: Updates lassen sich
    // direkt drüber installieren, ohne vorher zu deinstallieren.
    // Hinweis: Das Repo ist öffentlich, der Schlüssel ist also nicht geheim.
    signingConfigs {
        create("neon") {
            storeFile = file("neonpulse.keystore")
            storePassword = "neonpulse"
            keyAlias = "neonpulse"
            keyPassword = "neonpulse"
        }
    }

    buildTypes {
        debug {
            isMinifyEnabled = true
            signingConfig = signingConfigs.getByName("neon")
        }
        release {
            isMinifyEnabled = true
            // Ressourcen nicht wegoptimieren, sonst fehlen Icons im Watchface.
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("neon")
        }
    }
}
