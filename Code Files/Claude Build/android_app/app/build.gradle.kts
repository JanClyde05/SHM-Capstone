plugins {
  id("com.android.application")
}

android {
  namespace = "com.shmcapstone.span"
  compileSdk = 36

  defaultConfig {
    applicationId = "com.shmcapstone.span"
    minSdk = 26
    targetSdk = 36
    versionCode = 2
    versionName = "0.2.0"
  }

  buildTypes {
    release {
      isMinifyEnabled = false
    }
  }
  compileOptions {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
  }
  androidResources {
    noCompress += listOf("woff2", "png")
  }
}

// No library dependencies: the interface is the bundled web page, and the phone's own WebView, location and
// network classes do the rest.
dependencies {}
