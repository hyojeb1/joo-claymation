using UnrealBuildTool;

public class ClayProtoEditorTarget : TargetRules
{
	public ClayProtoEditorTarget( TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V7;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
		ExtraModuleNames.Add("ClayProto");
	}
}
