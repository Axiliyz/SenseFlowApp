import 'package:flutter/material.dart';

// Editorial Clinic palette — sage + warm cream, ink contrast, single signature accent.

// Light surfaces
const Color kLightScaffold   = Color(0xFFF5F1EA); // warm cream paper
const Color kLightSurface    = Color(0xFFFFFCF7); // off-white card
const Color kLightSurfaceHi  = Color(0xFFEDE8DF); // contrast tone
const Color kOnSurfaceLight  = Color(0xFF1A1F1B); // near-ink

// Dark surfaces
const Color kBgDark          = Color(0xFF10130F); // deep forest ink
const Color kPanelDark       = Color(0xFF181B16);
const Color kPanelDarkHi     = Color(0xFF1F231D);
const Color kOnSurfaceDark   = Color(0xFFF0EAE0); // warm parchment

// Brand: sage primary, warm peach secondary, plum tertiary
const Color kSageLight       = Color(0xFF3A6B52);
const Color kSageDark        = Color(0xFF86C7A0);
const Color kPeachLight      = Color(0xFFE08A5F);
const Color kPeachDark       = Color(0xFFF2A77E);
const Color kPlumLight       = Color(0xFF7A4A6A);
const Color kPlumDark        = Color(0xFFC898B6);
const Color kGoldLight       = Color(0xFFC9974A);
const Color kGoldDark        = Color(0xFFE5BB6A);
const Color kDustyBlueLight  = Color(0xFF5B7FAB);
const Color kDustyBlueDark   = Color(0xFF92B5DD);

// Backward-compat aliases (the rest of the codebase imports these names).
const Color kNeonCyan   = kPeachLight;
const Color kNeonBlue   = kSageLight;
const Color kNeonPurple = kPlumLight;
const Color kNeonMint   = kSageLight;
