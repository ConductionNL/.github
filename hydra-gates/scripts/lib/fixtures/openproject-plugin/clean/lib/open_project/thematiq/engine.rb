# frozen_string_literal: true
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>

module OpenProject::Thematiq
  class Engine < ::Rails::Engine
    include OpenProject::Plugins::ActsAsOpEngine
  end
end
