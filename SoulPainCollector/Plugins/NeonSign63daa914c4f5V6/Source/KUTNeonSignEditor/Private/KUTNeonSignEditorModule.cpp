// Copyright KATSU 2026 All Rights Reserved.

#include "Modules/ModuleManager.h"
#include "NSLNeonSign.h"
#include "PropertyEditorModule.h"
#include "IDetailCustomization.h"
#include "DetailLayoutBuilder.h"
#include "DetailCategoryBuilder.h"

/** Puts "Neon Sign" at the top of the sign's Details panel, so everything is in one place. */
class FNSLNeonSignDetails : public IDetailCustomization
{
public:
	static TSharedRef<IDetailCustomization> MakeInstance() { return MakeShared<FNSLNeonSignDetails>(); }
	virtual void CustomizeDetails(IDetailLayoutBuilder& B) override
	{
		B.EditCategory("Neon Sign", FText::GetEmpty(), ECategoryPriority::Important);
	}
};

class FKUTNeonSignEditorModule : public IModuleInterface
{
public:
	virtual void StartupModule() override
	{
		FPropertyEditorModule& PE = FModuleManager::LoadModuleChecked<FPropertyEditorModule>("PropertyEditor");
		PE.RegisterCustomClassLayout(ANSLNeonSign::StaticClass()->GetFName(), FOnGetDetailCustomizationInstance::CreateStatic(&FNSLNeonSignDetails::MakeInstance));
	}

	virtual void ShutdownModule() override
	{
		if (FPropertyEditorModule* PE = FModuleManager::GetModulePtr<FPropertyEditorModule>("PropertyEditor"))
		{
			PE->UnregisterCustomClassLayout(ANSLNeonSign::StaticClass()->GetFName());
		}
	}
};

IMPLEMENT_MODULE(FKUTNeonSignEditorModule, KUTNeonSignEditor)
