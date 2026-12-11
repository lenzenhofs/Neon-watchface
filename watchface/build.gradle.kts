plugins {
    alias(libs.plugins.android.application)
}

android {
    enableKotlin = false
    namespace = "de.neonpulse.watchface"
    compileSdk = 36

    defaultConfig {
        applicationId = "de.neonpulse.watchface"
        // Wetterdaten brauchen Watch Face Format v2 -> ab Wear OS 5 (API 34).
        // Die Pixel Watch 4 läuft mit Wear OS 6 und ist damit abgedeckt.
        minSdk = 34
        targetSdk = 36
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        debug {
            isMinifyEnabled = true
        }
        release {
            isMinifyEnabled = true
            // Ressourcen nicht wegoptimieren, sonst fehlen Icons im Watchface.
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
